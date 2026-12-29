"""Check continuous localization, spatial support and recovery using separate arithmetic."""

import json
import math
from collections import Counter
from fractions import Fraction
from itertools import combinations, product

import numpy as np
import pytest
from scipy.optimize import least_squares

import parallel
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


@pytest.mark.parametrize("wings", [False, True])
def test_wide_fit(monkeypatch, wings):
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
    result = ts.refine(cube, seed, t, wings=wings)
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
    cube[:, 28, 28] = np.nan
    require(ts.footprint(cube, t, bank) is not None, "0.506 of profile")
    cube[:, 28, 29] = np.nan
    require(ts.footprint(cube, t, bank) is None, "0.403 of profile")
    cube[:, 24:33, 24:33] = np.nan
    require(ts.footprint(cube, t, bank) is None, "missing source")


def rank(controls, z):
    require(len(controls) == 41 and all(map(math.isfinite, [*controls, z])), "control")
    return (1 + sum(c >= z for c in controls)) / 42


def check_site(site, kind):
    bright = kind in ("development", "transfer", "repeat", "wings")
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


def check_inputs(groups):
    reference = json.loads(ts.gv.frozen("phase-fixed.json", ts.ph.DIGESTS["fixed"]))["inputs"]

    def schedule(d):
        return {**d, "bins": [(b["count"], b["tdb_minus_2457000"]) for b in d["bins"]]}

    baseline = schedule(reference)
    for group in groups:
        require("inputs" in group and schedule(group["inputs"]) == baseline, "exposure schedule")
        for b in group["inputs"]["bins"]:
            digest = b["filenames_and_pixels_sha256"]
            require(len(digest) == 64 and bytes.fromhex(digest).hex() == digest, "pixel digest")


def test_masks_and_inputs():
    site_data = json.loads((ROOT / "support.json").read_bytes())
    check_inputs([site_data])
    with pytest.raises(ValueError, match="schedule"):
        check_inputs([{}])
    sites = records("transfer")
    ids = [7, 14, 15, 47, 54, 62]
    require([s["site"] for s in sites if s["expanded"]] == ids, "transfer branch")
    require([s["site"] for s in records("repeat") if s["expanded"]] == [55], "repeat branch")
    require(site_data["positions"] == [list(ts.sites()[0][i]) for i in ids], "mask positions")
    for i, row, n, m in zip(ids, site_data["counts"], [5, 0, 5, 0, 0, 8], [24, 5, 24, 23, 24, 24], strict=True):
        require(row["site"] == i and len(row["whole"]) == n and len(row["footprint"]) == m, "diagnostic")
        require(set(row["whole"]).issubset(row["footprint"]), "coverage")
        if m >= 12:
            require(row["footprint"] == sites[i]["bins"], "transfer coverage")
        else:
            require(sites[i]["status"] == "unavailable", "support floor")


def records(kind):
    data = json.loads((ROOT / f"{kind}.json").read_bytes())
    check_inputs(data)
    require(all(len(g["results"]) == len(g["positions"]) for g in data), "batch")
    sites = [s for g in data for s in g["results"]]
    centers = ts.sites()
    extra = centers[1][80:]
    spread = tuple(extra[round(i * 235 / 15)] for i in range(16))
    expected = {
        "development": ts.ph.centers(),
        "transfer": centers[0],
        "repeat": centers[1][16:80],
        "wings": centers[1][16:80],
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


@pytest.mark.parametrize("kind,counts", [("transfer", (244, 244)), ("repeat", (242, 244)), ("wings", (242, 244))])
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
    physical = Counter()
    crossing = unequal_pairs = 0
    for site in sites:
        for a, b in zip(site["rows"][:96], site["rows"][96:], strict=True):
            require((a["name"], b["name"]) == ("fixed", "swapped"), "order")
            if site["site"] % 2:
                a, b = b, a
            physical[joint(a), joint(b)] += 1
            if joint(a) != joint(b):
                if "audit" not in a or "audit" not in b:
                    crossing += 1
                elif any(a["raw"][key] != b["raw"][key] for key in ("motion", "offset")):
                    unequal_pairs += 1
    require((crossing, unequal_pairs) == (65, 42), "threshold and seed")
    require(physical == {(True, True): 1118, (False, False): 293, (True, False): 44, (False, True): 81}, "offsets")
    require(sum(r["audit"]["wide"]["trajectory"] and not joint(r) for r in rows if "audit" in r) == 14, "speed")


@pytest.mark.audit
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


@pytest.mark.parametrize("key", ["velocity_error_px_day", "max_error_px"])
def test_path_mutations(key):
    dt = np.array([-1.0, 0.0, 1.0, 0.0])
    bank = np.zeros((1, 7, 2))
    bank[0, 3:] = np.array([[0.1, 0], [0, 0.7], [0.3, 0], [0.2, 0]]) + [0.31, -0.19]
    job = (0, None, None, bank, np.zeros((1, 4, 2)), np.arange(3), dt[:3], dt)
    path = {"velocity_error_px_day": 0.1, "max_error_px": 0.7, "reference_error_px": 0.2}
    row = dict(
        motion=0,
        raw=dict(motion=0, offset=[0, 0]),
        par=None,
        name="fixed",
        outcome="detected",
        audit=dict(raw=path, wide=path.copy()),
    )
    site = dict(rows=[row], site=0, bins=[0, 1, 2])
    ts.check_paths(job, site, "transfer")
    row["audit"]["wide"][key] += 0.01
    with pytest.raises(ValueError, match="path errors"):
        ts.check_paths(job, site, "transfer")


def test_guard_decisions():
    lost = saved = 0
    for phase in ("fixed", "swapped"):
        prior = json.loads(ts.gv.frozen(f"phase-{phase}.json", ts.ph.DIGESTS[phase]))
        for site in prior["sites"]:
            for r in site["rows"]:
                if r.get("fit", {}).get("valid"):
                    rejected = r["correction"] > ts.LIMIT
                    saved += int(rejected and r["fit"]["error"] <= ts.LIMIT < r["raw_error"])
                    lost += int(not rejected and r["raw_error"] <= ts.LIMIT < r["fit"]["error"])
    require((saved, lost) == (7, 5), "discarded improvements and accepted regressions")


def test_spread_reversal():
    sites = records("spread")
    for flux, limits in ((3.64, (26, 48)), (7.28, (-28, -7)), (14.56, (-11, -5)), (29.12, (0, 0))):
        by_site = [
            sum(
                (1 if r["motion"] < 4 else -1)
                for r in s["rows"]
                if r["flux"] == flux and r["motion"] // 4 != 1 and joint(r)
            )
            for s in sites
        ]
        remaining = [sum(by_site) - x for x in by_site]
        require((min(remaining), max(remaining)) == limits, "delete one site")


def test_inclusive_footprint(monkeypatch):
    t = np.arange(13, dtype=float)
    cube = np.ones((13, 57, 57))
    bank = np.full((2, len(t), 2), 28.0)
    coverage = np.full_like(cube, np.nextafter(0.5, 1.0))
    coverage[0, 28, 28] = np.nextafter(0.5, 0.0)
    coverage[1] = 0.5
    monkeypatch.setattr(ts.mp.blind, "clean_cube", lambda *a, **kw: (cube, cube))
    monkeypatch.setattr(ts, "correlate", lambda *a, **kw: coverage)
    require(ts.footprint_support(cube, t, bank)[3] == list(range(1, 13)), "inclusive support")
    coverage[1, 28, 28] = coverage[0, 28, 28]
    require(ts.footprint(cube, t, bank) is None, "eleven bins")


def test_faint_losses():
    detected = [r for s in records("spread") for r in s["rows"] if r["flux"] == 3.64 and "audit" in r]
    require(sum(r["rank"] == 2 / 42 for r in detected) == 302, "rank margin")
    fits = [r["audit"]["wide"] for r in detected]
    outcomes = Counter((p["trajectory"], p["velocity_error_px_day"] <= ts.LIMIT) for p in fits)
    require(outcomes == {(False, False): 104, (False, True): 7, (True, False): 12, (True, True): 236}, "losses")


def test_spread_dispatch(monkeypatch):
    sizes = []

    def ordered(function, items, min_items):
        sizes.append(len(items))
        return [function(item) for item in items]

    def detect(*args):
        return dict(bins=list(range(12)), available=True, huber=dict(score=0.0))

    monkeypatch.setattr(ts.parallel, "ordered_map", ordered)
    monkeypatch.setattr(ts.gv, "detect", detect)
    monkeypatch.setattr(ts.pt, "plant", lambda frames, *_: frames)
    t = np.arange(12)
    frames = np.zeros((12, 2, 2))
    job = (0, frames, frames.astype(bool), np.zeros((1, 25, 2)), np.zeros((12, 13, 2)), t, t, np.r_[t, 0])
    site = ts.trial(job, controls=[], images=[frames] * 41, kind="spread")
    check_site(site, "spread")
    require(sizes == [41, 192], "control and injection dispatch")


def test_profile_transfer():
    from tess import profile_transfer as profile

    # Numerically integrate the squared x derivative independently of the Gaussian overlap formula.
    y, x = np.mgrid[-14:14:0.1, -14:14:0.1]
    core = x * np.exp(-0.5 * (x * x + y * y))
    wing = x * np.exp(-0.125 * (x * x + y * y)) / 16
    np.testing.assert_allclose(
        np.sum((0.7 * core + 0.3 * wing) ** 2) / np.sum(core**2), profile.INFORMATION, atol=1e-12, rtol=0
    )
    data = json.loads((ROOT / "profile.json").read_bytes())
    peaks = []
    for site, comparison in zip(records("wings"), data, strict=True):
        require(site["site"] == comparison["site"], "order")
        detected = [row for row in site["rows"] if row["outcome"] == "detected"]
        for row, (name, j, width, outcomes) in zip(detected, comparison["rows"], strict=True):
            require([name, j, width] == [row["name"], row["motion"], row["width"]], "pair")
            audit = row["audit"]["wide"]
            expected = max(audit["max_error_px"], audit["reference_error_px"])
            require(outcomes[0] == [expected, row["par"][4] / row["flux"]], "original")
            require(len(outcomes) == 4 and all(0 <= r < math.inf and 0 < f < math.inf for r, f in outcomes), "fit")
        if detected:
            peaks.append(np.max([r[3] for r in comparison["rows"]], axis=0)[:, 0])
    radius = max(
        max(r["audit"]["wide"][key] for key in ("reference_error_px", "max_error_px"))
        for s in records("development")
        for r in s["rows"]
        if r["outcome"] == "detected"
    )
    matrix = np.array(peaks)
    np.testing.assert_array_equal((matrix > radius).sum(axis=0), [13, 12, 5, 4])
    np.testing.assert_array_equal((matrix < matrix[:, :1]).sum(axis=0), [0, 34, 61, 61])


def check_transfer_split(case):
    from tess import control_transfer as ct

    # Enumerate all label orders. Compare the maximum of direct CDF differences
    # and the number of validation labels before each calibration label.
    m, n = case
    scores = [float(i) for i in range(m + n)]
    splits = []
    for indices in combinations(range(m + n), m):
        a = [x for i, x in enumerate(scores) if i in indices]
        b = [x for x in scores if x not in a]
        distance = max(abs(Fraction(sum(x <= t for x in a), m) - Fraction(sum(x <= t for x in b), n)) for t in scores)
        splits.append((a, b, distance))
    for a, b, distance in splits:
        tail = Fraction(sum(d >= distance for _, _, d in splits), len(splits))
        require(ct.rank_scan(a, b) == (distance, tail), "scan")
    for k in range(1, m + 1):
        hist = Counter(sum(x > a[-k] for x in b) for a, b, _ in splits)
        expected = tuple(Fraction(hist[j], len(splits)) for j in range(n + 1))
        for a, b, _ in splits:
            result = ct.rank_transfer(a, b, Fraction(k, m + 1))
            flags = sum(x > a[-k] for x in b)
            require((result.rank, result.cutoff, result.flags) == (k, a[-k], flags), "cut")
            require(result.mass == expected, "label counts")
    return len(splits)


def test_transfer_reference():
    cases = list(product(range(1, 6), repeat=2))
    sizes = parallel.ordered_map(check_transfer_split, cases, min_items=2)
    require(sizes == [math.comb(m + n, m) for m, n in cases], "complete reference grid")


def test_budget():
    from tess import control_transfer as ct

    limit = Fraction(1, 20)
    require(ct.zero_flag_budget(1, Fraction(1, 2), Fraction(2, 5)) == 2, "nonunit numerator")
    require(ct.zero_flag_budget(183, Fraction(5, 100), limit) == 71, "ninth calibration score")
    require(ct.zero_flag_budget(183, Fraction(1, 100), limit) == 19 * 183, "largest calibration score")
    for m in range(1, 6):
        for k in range(1, m + 1):
            level = Fraction(k, m + 1)
            n = ct.zero_flag_budget(m, level, limit)
            for size in (n - 1, n):
                training = [float(i) for i in range(m)]
                validation = [float(m + i) for i in range(size)]
                p = ct.rank_transfer(training, validation, level).mass[0]
                require((p <= limit) == (size == n), "minimum")
    for count, prob in ((0, limit), (True, limit), (1, 0.0), (1, Fraction(0)), (1, Fraction(1))):
        with pytest.raises(ValueError):
            ct.zero_flag_budget(count, Fraction(1, 2), prob)


def test_invalid_transfer():
    from tess import control_transfer as ct

    for bad in ([], [math.inf], [math.nan], [None], [True], [0.0], [1.0, 1.0]):
        for a, b in ((bad, [0.0]), ([0.0], bad)):
            with pytest.raises(ValueError):
                ct.rank_transfer(a, b, Fraction(1, 2))
            with pytest.raises(ValueError):
                ct.rank_scan(a, b)
    for level in (Fraction(0), Fraction(1), Fraction(1, 3), 0.5):
        with pytest.raises(ValueError):
            ct.rank_transfer([0.0], [1.0], level)


def test_shared_background_control():
    from tess import control_transfer as ct

    def grid(name):
        groups = json.loads((ROOT / f"{name}.json").read_bytes())
        return [(tuple(p), s) for g in groups for p, s in zip(g["positions"], g["results"], strict=True)]

    spread, blanks, repeat = grid("spread"), grid("blanks"), grid("repeat")
    blocks = records("spread")
    controls = blocks[0]["controls"]
    nulls = json.loads((ROOT.parent / "pixel_localization.json").read_bytes())["nulls"]
    ids = [i for i, r in enumerate(nulls) if r["available"] and i not in ts.px.HELD]
    require([ids[18], ids[29]] == [24, 36], "calibration identity")
    require(controls == [nulls[i]["huber"]["score"] for i in ids], "ordered controls")
    held = [p for p, _ in spread + repeat]
    train = ct.disjoint_scores(blanks, held, controls)
    require(len(train) == 183, "split")
    with pytest.raises(ValueError, match="duplicate"):
        ct.disjoint_scores(blanks * 2, held, controls)
    with pytest.raises(ValueError, match="resolution"):
        ct.disjoint_scores(blanks[:50], held, controls)
    require(len(ct.disjoint_scores(blanks[:50], held, controls, level=Fraction(1, 20))) >= 19, "coarser split")
    x, y = held[0]
    with pytest.raises(ValueError, match="overlapping"):
        ct.disjoint_scores([((x + 1, y), blocks[0])], held, controls)
    with pytest.raises(ValueError, match="overlapping"):
        ct.disjoint_scores(blanks, held + [(x + 1, y)], controls)
    (x, y), block = next((p, s) for p, s in blanks if p not in held and s.get("controls") == controls)
    with pytest.raises(ValueError, match="overlapping"):
        ct.disjoint_scores([*blanks, ((x + 1, y), block)], held, controls)
    validation = [s for _, s in repeat if s.get("controls") == controls]
    require(len(validation) == 55, "validation")
    scores = [s["null"]["score"] for s in validation]
    distance, tail = ct.rank_scan(train, scores)
    require(distance == Fraction(1276, 183 * 55) and abs(float(tail) - 0.4590256344523219) < 1e-14, "pooled scan")
    for level, flags, counts in [(1, 0, [99, 438, 618, 660]), (5, 3, [202, 508, 656, 672])]:
        result = ct.rank_transfer(train, scores, Fraction(level, 100))
        cut = result.cutoff
        require(cut == sorted(train, reverse=True)[level * (len(train) + 1) // 100 - 1], "rank")
        require(result.flags == flags, "flags")
        require(sum(result.mass) == 1 and len(result.mass) == 56, "total")
        if level == 1:
            require(result.mass[0] == Fraction(183, 238), "maximum")
        else:
            require(abs(float(result.mass[3]) - 0.196465) < 1e-6, "three flags")
        require(sum(s["null"]["score"] > cut for s in validation) == flags, "alarms")
        measured = [r for s in blocks if s["controls"] == controls and s["null"]["score"] <= cut for r in s["rows"]]
        require(len(measured) == 14 * 192 and all("audit" in r for r in measured if r["score"] > cut), "support")
        require(
            [sum(joint(r) for r in measured if r["flux"] == f and r["score"] > cut) for f in ts.FLUX] == counts, "joint"
        )

    extra = json.loads((ROOT / "omission.json").read_bytes())

    def deletions(site, scores):
        higher = np.asarray(site["controls"]) >= np.asarray(scores)[:, None]
        require(higher.shape == (len(scores), 41), "control count")
        return higher.sum(axis=1, keepdims=True) - higher <= 1

    extreme = np.isin(np.arange(41), [18, 29])
    flags = [deletions(s, [s["null"]["score"]])[0] for _, s in repeat + blanks if "controls" in s]
    require(len(flags) == 297, "blank coverage")
    np.testing.assert_array_equal(np.sum(flags, axis=0), np.where(extreme, 25, 13))
    admitted = []
    for i, site in enumerate(blocks):
        require(set(np.argsort(site["controls"])[-2:]) == {18, 29}, "top scores")
        require(not deletions(site, [site["null"]["score"]]).any(), "veto")
        passing = deletions(site, [r["score"] for r in site["rows"]])
        new = passing & np.array(["audit" not in r for r in site["rows"]])[:, None]
        np.testing.assert_array_equal(new, new[:, 18:19] & extreme)
        admitted.extend([i, k] for k in np.flatnonzero(new[:, 18]))
    require(admitted == [item[:2] for item in extra], "new admissions")
    for i, k, row in extra:
        original = blocks[i]["rows"][k]
        require(
            all(row[key] == original[key] for key in ("name", "motion", "width", "flux", "site", "score")), "identity"
        )
    require([sum(joint(r) for _, _, r in extra if r["flux"] == f) for f in ts.FLUX] == [39, 41, 5, 0], "extra recovery")


def test_both_omissions_must_reproduce_the_same_fit(monkeypatch):
    from tess import control_transfer as ct

    inputs = json.loads((ROOT / "spread.json").read_bytes())[0]["inputs"]
    monkeypatch.setattr(ts, "load", lambda *_: [((0,), inputs)])
    monkeypatch.setattr(ct.parallel, "ordered_map", lambda fn, jobs, **_: list(map(fn, jobs)))
    monkeypatch.setattr(ct, "extra_fits", lambda pair: [pair[2]])
    with pytest.raises(ValueError, match="omission changes"):
        ct.run(None)
