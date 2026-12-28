"""Check continuous localization, spatial support and recovery using separate arithmetic."""

import json
import math
from collections import Counter
from itertools import product

import numpy as np
import pytest
from scipy.optimize import least_squares

from tess import trajectory_support as ts
from tess.field_reader import require

ROOT = ts.px.PROTOCOL.parent / "trajectory-support"


def test_bins_preserve_bits():
    labels = np.array([0, 1, 1, 1, 2, 2])
    frames = np.sin(np.arange(54)).reshape(6, 3, 3)
    mask = np.zeros((3, 3, 3), bool)
    mask[1, 2, 0] = True
    frames[2, 2, 0] = np.nan
    out = ts.combine(frames, ts.intervals(labels, 3), mask)
    require(out.tobytes() == ts.px.combine(frames, labels, mask).tobytes(), "bin rounding")
    for bad in ([], [0, 2], [1, 1, 2], [0, 1, 0, 2]):
        with pytest.raises(ValueError, match="bin order"):
            ts.intervals(np.array(bad), 3)


def test_wide_fit(monkeypatch):
    t = np.linspace(-3, 3, 56)
    y, x = np.indices((31, 31))
    seed = np.column_stack([15 + 1.5 * t, 15 + 0.3 * t])
    truth = seed + [0.4, -0.1] + t[:, None] * [1.58, 0.1]
    d = (x - truth[:, 0, None, None]) ** 2 + (y - truth[:, 1, None, None]) ** 2
    cube = 10 * np.exp(-d / 1.62) + 0.015 * np.sin(x + 2 * y + t[:, None, None] * 11)

    def checked(fun, initial, *, jac, **kwargs):
        p = np.array([0.2, -0.1, 0.1, 0.05, 12.0, 0.9])
        step = np.eye(6) * 1e-6
        expected = np.stack([(fun(p + h) - fun(p - h)) / 2e-6 for h in step], axis=1)
        np.testing.assert_allclose(jac(p), expected, atol=2e-6, rtol=2e-6)
        return least_squares(fun, initial, jac=jac, **kwargs)

    monkeypatch.setattr(ts, "least_squares", checked)
    result = ts.refine(cube, seed, t)
    require(result is not None, "fit")
    np.testing.assert_allclose(result[:4], [0.4, -0.1, 1.58, 0.1], atol=0.06)
    monkeypatch.setattr(ts, "DELTA", np.zeros(6))
    require(ts.refine(cube, seed, t) is None, "velocity boundary")
    require(ts.refine(cube * 0, seed, t) is None, "flat")
    require(ts.refine(np.full_like(cube, np.nan), seed, t) is None, "empty")
    with pytest.raises(ValueError, match="geometry"):
        ts.refine(cube, seed, t[::-1])


def test_outer_mask():
    t = np.arange(56) / 8
    y, x = np.indices((57, 57))
    cube = np.sin(t[:, None, None] * 13 + x * 2 + y * 3)
    bank = np.full((1, len(t), 2), 28.0)
    cube[:, :, 16] = np.nan
    require(ts.gv.detect(cube, t, bank) is None, "whole window")
    require(ts.footprint(cube, t, bank) is not None, "aperture")
    cube[:, 24:33, 24:33] = np.nan
    require(ts.footprint(cube, t, bank) is None, "missing source")


def rank(controls, z):
    require(len(controls) == 41 and all(map(math.isfinite, [*controls, z])), "control")
    return (1 + sum(c >= z for c in controls)) / 42


def check_site(site, kind):
    bright = kind in ("development", "transfer", "repeat")
    rows = site["rows"]
    if site["status"] in ("unavailable", "calibration_support"):
        require(not rows and "blank" not in site, "unavailable")
        return
    controls = site["controls"]
    p = rank(controls, site["null"]["score"])
    require(site["blank"] == p and site["status"] == ("alarm" if p <= 0.05 else "clear"), "blank rank")
    bins = site["bins"]
    require(bins == sorted(set(bins)) and len(bins) >= 12 and 0 <= min(bins) <= max(bins) < 56, "support")
    if p <= 0.05 or kind == "blanks":
        require(not rows, "veto")
        return
    phases = ["population"] if kind == "population" else ["fixed", "swapped"]
    fluxes = [29.12] if bright else [3.64, 7.28, 14.56, 29.12]
    expected = list(product(phases, range(2 if bright else 12), [0.8, 1.0], fluxes))
    require([(r["name"], r["motion"], r["width"], r["flux"]) for r in rows] == expected, "schedule")
    for r in rows:
        require(r["site"] == site["site"] and r["rank"] == rank(controls, r["score"]), "plant rank")
        detected = r["rank"] <= 0.05
        require(
            r["outcome"] == ("detected" if detected else "below_threshold") and ("audit" in r) == detected, "decision"
        )
        if not detected:
            continue
        phase = ((r["motion"] if bright else r["site"]) + (r["name"] == "swapped")) % 2
        dx, dy = ((0.31, -0.19), (-0.14, 0.43))[phase]
        x, y = r["raw"]["offset"]
        paths = r["audit"]
        par = r["par"]
        if par is None:
            require(paths["raw"] == paths["wide"], "fallback")
            par = [0] * 6
        require(len(par) == 6 and all(map(math.isfinite, par)), "parameters")
        for name, u, v in (("raw", 0, 0), ("wide", par[0], par[1])):
            error = math.hypot(x + u - dx, y + v - dy)
            require(abs(paths[name]["reference_error_px"] - error) < 1e-4, "phase")
        for path in paths.values():
            ref, peak, velocity = (path[k] for k in ("reference_error_px", "max_error_px", "velocity_error_px_day"))
            require(all(0 <= a < math.inf for a in (ref, peak, velocity)), "error")
            require(path["localized"] is (ref <= 1.5) and path["trajectory"] is (max(peak, ref) <= 1.5), "path")


def records(kind):
    data = json.loads((ROOT / f"{kind}.json").read_bytes())
    sites = [s for g in data for s in g["results"]]
    centers = ts.sites()
    extra = centers[1][80:]
    spread = tuple(extra[round(i * 235 / 15)] for i in range(16))
    expected = {
        "development": ts.ph.centers(),
        "transfer": centers[0],
        "repeat": centers[1][16:80],
        "population": centers[1][:16],
        "blanks": extra,
        "spread": spread,
    }[kind]
    require(tuple(tuple(p) for g in data for p in g["positions"]) == expected, "grid")
    require([s["site"] for s in sites] == list(range(len(expected))), "sites")
    for site in sites:
        check_site(site, kind)
    return sites


def test_mutants():
    site = records("transfer")[0]
    row = site["rows"][0]
    with pytest.raises(ValueError, match="schedule"):
        check_site(dict(site, rows=site["rows"][1:]), "transfer")
    with pytest.raises(ValueError, match="plant rank"):
        check_site(dict(site, rows=[dict(row, rank=1), *site["rows"][1:]]), "transfer")
    row["audit"]["wide"]["reference_error_px"] += 0.05
    with pytest.raises(ValueError, match="phase"):
        check_site(site, "transfer")


def joint(row, method="wide"):
    if "audit" not in row:
        return False
    p = row["audit"][method]
    return p["trajectory"] and p["velocity_error_px_day"] <= 0.5568412831362575


@pytest.mark.parametrize("kind,counts", [("transfer", (244, 244)), ("repeat", (242, 244))])
def test_bright(kind, counts):
    sites = records(kind)
    for phase, total in zip(("fixed", "swapped"), counts, strict=True):
        rows = [r for s in sites for r in s["rows"] if r["name"] == phase]
        require(sum(map(joint, rows)) == total >= 231, "scheduled")
        selected = [r for r in rows if "audit" in r]
        require(len(selected) == total and len({r["site"] for r in selected}) == 61, "represented")

        def tail(key, selected=selected):
            values = sorted(r["audit"][key]["max_error_px"] for r in selected)
            return np.median(values), values[math.ceil(0.95 * len(values)) - 1]

        for other in ("issued", "raw"):
            require(all(a < b for a, b in zip(tail("wide"), tail(other), strict=True)), "tail")


def test_local_grid():
    rows = [r for s in records("population") for r in s["rows"]]
    require(len(rows) == 1536, "trials")
    require(Counter(r["flux"] for r in rows if joint(r)) == {3.64: 12, 7.28: 182, 14.56: 356, 29.12: 384}, "flux")


def test_blank_support():
    sites = records("repeat") + records("blanks")
    require(
        Counter((s["status"], s["expanded"]) for s in sites)
        == {("alarm", False): 13, ("clear", False): 273, ("clear", True): 11, ("unavailable", True): 3},
        "blank support",
    )


def test_spread():
    sites = records("spread")
    blanks = records("blanks")
    for i, site in enumerate(sites):
        old = blanks[round(i * 235 / 15)]
        require(
            all(site[k] == old[k] for k in ("status", "expanded", "controls", "blank", "null", "bins")), "paired blank"
        )
    rows = [r for s in sites for r in s["rows"]]
    require(len(rows) == 3072, "both phases")
    require(Counter(r["flux"] for r in rows if joint(r)) == {3.64: 236, 7.28: 603, 14.56: 754, 29.12: 768}, "flux")
    require(Counter(r["motion"] // 4 for r in rows if joint(r)) == {0: 792, 1: 788, 2: 781}, "distance")
    pairs = Counter((joint(a), joint(b)) for s in sites for a, b in zip(s["rows"][:96], s["rows"][96:], strict=True))
    require(pairs == {(True, True): 1118, (False, False): 293, (True, False): 73, (False, True): 52}, "paired phases")


def test_development_replays_original_peaks():
    sites = records("development")
    for phase in ("fixed", "swapped"):
        previous = json.loads((ROOT.parent / f"phase-{phase}.json").read_bytes())
        count = 0
        for old, site in zip(previous["sites"], sites, strict=True):
            current = [r for r in site["rows"] if r["name"] == phase]
            detected = [r for r in old["rows"] if r["outcome"] == "detected"]
            for a, b in zip(detected, current, strict=True):
                require((a["truth"], a["width"], a["raw"]) == (b["motion"], b["width"], b["raw"]), "raw")
                for key in ("raw", "issued"):
                    require(a["path"][key] == b["audit"][key], "original path")
                require(joint(b), "development")
                count += 1
        require(count == 136, "detections")
