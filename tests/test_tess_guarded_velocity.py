"""Recount both velocity schedules independently of the fitter and detector."""

import json
import math
from collections import Counter
from itertools import product
from statistics import median

import numpy as np
import pytest

from tess import guarded_velocity as gv
from tess.field_reader import require


def recount(record, cohort):
    radius = 0.5568412831362575
    sites = gv.COHORTS[cohort]
    require(record["limit"] == radius and record["scheduled"] == 144 and len(record["sites"]) == 36, "schedule")
    counts = Counter()
    paired = {}
    errors = []
    raw_errors = []
    for i, (site, center) in enumerate(zip(record["sites"], sites, strict=True)):
        require(site["site"] == i and tuple(site["center"]) == center and site["zero"], "site")
        rows = site["rows"]
        require([(r["truth"], r["width"]) for r in rows] == list(product(range(2), (0.8, 1.0))), "row identity")
        if cohort == "held":
            require(all("previous_error" not in r and "correction" not in r for r in rows), "guard field in held")
        if "outcome" in site:
            loss = site["outcome"]
            require(
                loss in ("unavailable", "calibration_support")
                and all(r["outcome"] == loss and set(r) == {"truth", "width", "outcome"} for r in rows),
                "masked outcome",
            )
            counts[loss] += len(rows)
            continue
        controls = site["controls"]
        bins = site["null"]["bins"]
        require(len(controls) == 41 and all(map(math.isfinite, controls)), "controls")
        require(len(bins) >= 12 and sorted(set(bins)) == bins and min(bins) >= 0 and max(bins) < 56, "bins")
        counts["whole"] += int(site["whole"]["available"])

        def rank(row, controls=controls, bins=bins):
            require(row["available"] and row["bins"] == bins and math.isfinite(row["huber"]["score"]), "support")
            return (1 + sum(c >= row["huber"]["score"] for c in controls)) / 42

        blank = rank(site["null"])
        require(blank == site["blank_tail"], "blank rank")
        hits = []
        for row in rows:
            p = rank(row)
            outcome = "unplanted_alarm" if blank <= 0.05 else "below_threshold" if p > 0.05 else "detected"
            require(p == row["rank_tail"] and outcome == row["outcome"], "classification")
            counts[outcome] += 1
            if outcome != "detected":
                require("issued_error" not in row, "unissued")
                continue
            raw = row["raw_error"]
            fit = row.get("fit", {})
            require(row["native_supported"] == bool(fit), "fit support")
            previous = fit["error"] if fit.get("valid") else raw
            issued = previous
            require(0 <= raw < math.inf and 0 <= previous < math.inf, "invalid error")
            if cohort == "guarded":
                require(previous == row["previous_error"], "previous error")
                if fit.get("valid"):
                    norm = math.hypot(*fit["parameters"][2:4])
                    require(math.isclose(norm, row["correction"], rel_tol=1e-14), "correction")
                    if norm > radius:
                        issued = raw
                        counts["switch"] += 1
            inside = issued <= radius
            require(issued == row["issued_error"] and row["within"] is inside, "issued")
            hits.append(inside)
            counts["raw"] += int(raw <= radius)
            counts["prior"] += int(previous <= radius)
            counts["issued"] += int(inside)
            errors.append(issued)
            raw_errors.append(raw)
            if inside != (previous <= radius):
                paired[i] = paired.get(i, 0) + int(inside) - int(previous <= radius)
        counts["represented"] += int(bool(hits))
        counts["perfect"] += int(bool(hits) and all(hits))
        counts["all_four"] += int(sum(hits) == 4)
    return counts, paired, median(errors) if errors else None, median(raw_errors) if raw_errors else None


def load(cohort):
    return json.loads(gv.frozen(f"velocity_{cohort}.json", gv.RECORDS[cohort]))


def test_recovery():
    gv.check_spacing()
    counts, _, _, _ = recount(load("held"), "held")
    require(
        counts
        == Counter(
            whole=32,
            unplanted_alarm=12,
            detected=132,
            raw=132,
            prior=127,
            issued=127,
            represented=33,
            perfect=28,
            all_four=28,
        ),
        "first cohort",
    )
    counts, paired, issued, raw = recount(load("guarded"), "guarded")
    require(
        counts
        == Counter(
            whole=32,
            unplanted_alarm=4,
            below_threshold=2,
            detected=138,
            raw=136,
            prior=134,
            issued=135,
            represented=35,
            perfect=33,
            all_four=32,
            switch=5,
        ),
        "second cohort",
    )
    require(paired == {25: 1} and issued < raw, "paired comparisons")


@pytest.mark.parametrize("field", ["width", "bins", "within", "issued_error", "outcome", "rank_tail"])
def test_damaged_row(field):
    data = load("guarded")
    data["sites"][0]["rows"][0][field] = None
    with pytest.raises(ValueError):
        recount(data, "guarded")


def test_reject_empty():
    data = load("held")
    data["sites"] = []
    with pytest.raises(ValueError, match="schedule"):
        recount(data, "held")


def test_correction_boundary():
    fit = {"valid": True, "parameters": [0, 0, 3, 4, 1, 1]}
    require(gv.choose_fit(fit, 5, True) == (True, 5.0), "inclusive")
    require(gv.choose_fit(fit, 4, True) == (False, 5.0), "correction rejected")
    require(gv.choose_fit(fit, 4, False) == (True, 5.0), "original rule")
    require(gv.choose_fit({"valid": False}, 5, True) == (False, None), "invalid fit")
    require(gv.choose_fit({}, 5, True) == (False, None), "missing rectangle")


def test_support_of_all_paths():
    valid = np.ones((4, 57, 57), bool)
    valid[0, 0, 0] = False
    valid[1, 28 + 14, 30 + 14] = False
    valid[2, 28, 30 + 15] = False
    bank = np.full((2, 4, 2), 28.0)
    bank[1, :, 0] = 30
    bank[1, 3, 0] = 43
    require(gv.support(valid, bank) == [0, 2], "footprint")
    # Rounding 28.5 after removing the seven-pixel border selects 29.
    bank[1, 2, 0] = 28.5
    valid[2, 28, 43] = False
    require(gv.support(valid, bank) == [0], "half pixel")
    with pytest.raises(ValueError, match="invalid bank"):
        gv.support(valid, bank[:0])


@pytest.mark.parametrize("n", [1, 2, 7, 8, 40, 601])
def test_time_median(n):
    from tess.blind_search import _time_median

    panel = np.cos(np.arange(n * 30, dtype=float)).reshape(n, 5, 6).transpose(0, 2, 1)
    cases = [panel, panel[::-1]]
    for value in (0.0, -0.0, np.inf, np.nan):
        changed = panel.copy()
        changed[0, 1, 2] = value
        if n > 1 or not np.isnan(value):
            cases.append(changed)
    if n > 1:
        missing = panel.copy()
        missing[0] = np.nan
        cases.append(missing)
    for sample in cases:
        before = sample.tobytes()
        expected = np.nanmedian(sample, axis=0)
        got = _time_median(sample)
        require(got.tobytes() == expected.tobytes() and before == sample.tobytes(), "median drift")


def test_observer_import_restores_path(monkeypatch):
    import sys
    from types import SimpleNamespace

    before = sys.path.copy()
    monkeypatch.delitem(sys.modules, "blind_search_s19", raising=False)
    try:
        require(callable(gv.load_search().tess_positions) and sys.path == before, "observer path leak")
        sys.modules["blind_search_s19"] = SimpleNamespace(__file__=__file__)
        with pytest.raises(ValueError, match="unexpected observer"):
            gv.load_search()
        require(sys.path == before, "failed import leaked path")
    finally:
        sys.modules.pop("blind_search_s19", None)


@pytest.mark.parametrize("case", ["whole", "partial", "reduced", "unavailable", "calibration_support"])
def test_site_decisions(case, monkeypatch):
    monkeypatch.setenv("GOROROBA_WORKERS", "1")
    sizes = []
    dispatch = gv.parallel.ordered_map

    def record(function, items, **kwargs):
        sizes.append(len(items))
        return dispatch(function, items, **kwargs)

    monkeypatch.setattr(gv.parallel, "ordered_map", record)
    bins = list(range(16, 39 if case == "reduced" else 40))
    cube = np.zeros((56, 2, 2))
    bank = np.zeros((1, 56, 2))
    sources = np.zeros((2, 57, 2))
    original = {"available": case in ("whole", "reduced"), "bins": bins, "huber": {"score": 0.0}}
    monkeypatch.setattr(gv.px, "detect", lambda *_: (original, None))
    monkeypatch.setattr(gv.pt, "plant", lambda frames, *_: frames)
    monkeypatch.setattr(gv.px, "combine", lambda frames, *_: frames)

    def score(frames, *_):
        if case == "unavailable":
            return None
        if case == "calibration_support" and frames[0, 0, 0] == 2:
            return {"bins": bins[1:]}
        return {"available": True, "bins": bins, "huber": {"score": float(frames[0, 0, 0])}}

    monkeypatch.setattr(gv, "detect", score)
    controls = [1.0] * 41
    cals = cube + np.arange(2, 43)[:, None, None, None]
    result = gv.process(
        (0, gv.GUARDED[0], cube, cube, np.arange(56), np.arange(56), None, bank, sources, controls, {}, cals, True)
    )
    require(sizes.count(41) == int(case in ("partial", "reduced", "calibration_support")), "calibration dispatch")
    if case in ("whole", "partial", "reduced"):
        require(result["controls"] == ([1.0] * 41 if case == "whole" else list(range(2, 43))), "wrong controls")
        require([r["outcome"] for r in result["rows"]] == ["below_threshold"] * 4, "threshold")
    else:
        require(result["outcome"] == case and len(result["rows"]) == 4, "lost schedule")
        data = load("guarded")
        data["sites"][0] = result
        require(recount(data, "guarded")[0][case] == 4, "masked losses")
        result["rows"].pop()
        with pytest.raises(ValueError, match="row identity"):
            recount(data, "guarded")


def test_held_has_no_guard_fields():
    data = load("held")
    data["sites"][0]["rows"][0]["correction"] = 1
    with pytest.raises(ValueError, match="guard field"):
        recount(data, "held")


def test_replay_cli(monkeypatch):
    import sys

    data = load("guarded")

    def replay(root, cohort, *, match_banks):
        require(cohort == "guarded", "cohort")
        return data.copy()

    monkeypatch.setattr(gv, "replay", replay)
    monkeypatch.setattr(sys, "argv", ["replay", "guarded", "--data", ".", "--check"])
    gv.main()
    sys.argv.append("--match-banks")
    with pytest.raises(ValueError, match="matched"):
        gv.main()


@pytest.mark.parametrize("lost", [True, False])
def test_paired_and_native_support(monkeypatch, lost):
    monkeypatch.setenv("GOROROBA_WORKERS", "1")
    bins = list(range(16, 40))
    cube = np.zeros((56, 57, 57))
    cube[16, 28, 28] = np.nan
    times = np.arange(56)
    bank = np.full((1, 112, 2), 28.0)
    sources = np.full((2, 57, 2), 28.0)
    blank = dict(available=True, bins=bins, huber=dict(score=0.0))
    monkeypatch.setattr(gv.px, "detect", lambda *_: (blank, None))
    monkeypatch.setattr(gv.pt, "plant", lambda frames, path, flux, width: frames + flux)
    monkeypatch.setattr(gv.px, "combine", lambda frames, *_: frames)

    def score(frames, *_):
        if frames[0, 0, 0] == 0:
            return blank
        if lost:
            return None
        return dict(available=True, bins=bins, huber=dict(score=4.0), raw=dict(motion=0, offset=[0, 0]))

    monkeypatch.setattr(gv, "detect", score)
    monkeypatch.setattr(gv.vr, "fit_native", lambda *_: pytest.fail("masked fit"))
    job = (0, gv.GUARDED[0], cube, cube, times, times, times, bank, sources, [1.0] * 41, {"common": 0.5}, [], True)
    if lost:
        with pytest.raises(ValueError, match="changed paired support"):
            gv.process(job)
    else:
        rows = gv.process(job)["rows"]
        require(
            len(rows) == 4 and all(not r["native_supported"] and r["raw_error"] == r["issued_error"] for r in rows),
            "raw fallback",
        )
