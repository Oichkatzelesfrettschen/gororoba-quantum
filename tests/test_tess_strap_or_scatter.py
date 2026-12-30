"""The strap or scatter study: its self-test, and the replay of its records on demand."""

import importlib.util
import json
import sys
from collections.abc import Callable
from pathlib import Path
from statistics import NormalDist
from types import ModuleType
from typing import Any

import numpy as np
import pytest
from numpy.testing import assert_equal as equal

FOLDER = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"
RECORDS = FOLDER / "strap-or-scatter"


@pytest.fixture(scope="module")
def study() -> ModuleType:
    # The script puts its own folder on the path for its sibling modules.
    spec = importlib.util.spec_from_file_location("strap_or_scatter", FOLDER / "strap_or_scatter.py")
    if spec is None or spec.loader is None:
        raise ImportError("strap_or_scatter.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["strap_or_scatter"] = module
    spec.loader.exec_module(module)
    return module


def text(record: object) -> str:
    return json.dumps(record, indent=1, sort_keys=True) + "\n"


def test_the_self_test(study: ModuleType) -> None:
    study.self_test()


def test_a_window_score_reads_the_ten_bins_after_the_gap(study: ModuleType) -> None:
    time = np.r_[np.arange(30.0), 60 + np.arange(30.0)] / 4
    tables = np.zeros((86, 3, 2, 60, 2))
    tables[..., 1] = 4.0
    tables[1:85, 0, 0, 30:40, 0] = np.arange(84)[:, None]
    tables[85, 0, 0, 30:40, 0] = 1e6
    tables[1:85, 0, 0, 40:, 0] = 1e6
    got = study.track_windows(tables, time)
    equal(got["window_score"][2], study.sd.rounded(2 / 2 * np.sqrt(10)))
    equal(got["bin_medians"], [study.sd.rounded(41.5 / 2)] * 10)
    equal(got["correlation_by_tracks_apart"]["1"], 1.0)
    tables[1:85, 0, 0, 30:40, 0] = (-1.0) ** np.arange(84)[:, None]
    equal(study.track_windows(tables, time)["correlation_by_tracks_apart"], {"1": -1.0, "2": 1.0, "4": 1.0, "8": 1.0})


Profile = Callable[[np.ndarray], np.ndarray]


def hump(d: np.ndarray, at: float = 5.0) -> np.ndarray:
    return np.exp(-((d - at) ** 2) / 18)


def edge(d: np.ndarray) -> np.ndarray:
    return np.where(abs(d - 5) < 10, np.sin(2 * (d - 5)), 0.0)


@pytest.mark.parametrize(
    ("profile", "verdict"),
    [
        (hump, "holds"),
        (lambda d: 1.25 * hump(d), "holds"),
        (lambda d: 1.35 * hump(d), "fails"),
        (lambda d: 0.65 * hump(d), "fails"),
        (lambda d: hump(d) + 0.4 * edge(d), "fails"),
        (lambda d: hump(d, 5.7), "holds"),
        (lambda d: hump(d, 5.7) + hump(d, 35), "fails"),
    ],
    ids=["same", "larger", "too large", "too small", "another shape", "moved a little", "repeated apart"],
)
def test_two_scans_match_by_the_distance_to_their_own_strap_group(
    study: ModuleType, profile: Profile, verdict: str
) -> None:
    bright, dim = ({"bins": {"0": {"raw_columns": [v] * 61}}} for v in (300.0, 299.0))

    def record(group: int, shape: Profile) -> dict[str, Any]:
        d = np.arange(-65.0, 61.0)
        scores = shape(d) + 0.01 * np.sin(1.7 * d)
        rows = {str(k): [group + x, y] for k, (x, y) in enumerate(zip(d.tolist(), scores.tolist(), strict=True))}
        return {"strap_group": [group, group + 9], "positions": rows}

    first, second = record(973, hump), record(1195, profile)
    equal(study.band_match(first, second, bright)["SS-7"], verdict)
    equal(study.band_match(first, second, dim)["SS-7"], "no test")


def test_a_scan_without_light_beside_the_strap_matches_no_flat_stretch(study: ModuleType) -> None:
    d = np.arange(-65.0, 61.0)
    lone = np.where(abs(d - 5) < 10, hump(d), 0.0)
    rows = {str(k): [973 + x, y] for k, (x, y) in enumerate(zip(d.tolist(), lone.tolist(), strict=True))}
    record = {"strap_group": [973, 982], "positions": rows}
    got = study.band_match(record, record, {"bins": {"0": {"raw_columns": [400.0] * 61}}})
    equal((got["SS-7"], got["largest_correlation_apart"] < 0.9), ("holds", True))


def test_a_far_position_keeps_every_track_and_bin_from_every_strap(study: ModuleType) -> None:
    shifts = np.array(study.SHIFTS)
    columns = np.linspace(960, 968, 84)[:, None] - 0.33 * np.arange(20)
    got = study.verdicts(np.ones((len(shifts), 84, 20, 3)) + shifts[:, None, None, None] % 7, shifts, columns)
    centers = columns[:, :10].ravel() + shifts[:, None]
    far = np.array([min(study.sd.strap_distance(c)[0] for c in (*row[::9], row.min(), row.max())) for row in centers])
    sides = {"below": centers.max(axis=1) < 973, "above": centers.min(axis=1) > 982}
    equal(got["far_positions"], {name: int((side & (far >= study.FAR)).sum()) for name, side in sides.items()})


def scan(profile: Profile, equal_part: Profile | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    shifts, columns = np.arange(-60, 66), np.tile(967.85 - 0.33 * np.arange(20), (84, 1))
    fits = np.ones((126, 84, 20, 3))
    at = 967.85 + shifts - 973
    fits[..., 0], fits[..., 2] = profile(at)[:, None, None], (equal_part or profile)(at)[:, None, None]
    return fits, shifts, columns


def wave(d: np.ndarray) -> np.ndarray:
    return np.where(abs(d - 5) < 30, np.sin((d - 5) / 3), 0.0)


@pytest.mark.parametrize(
    ("key", "profile", "equal_part", "verdict"),
    [
        ("SS-3", lambda d: 2 * hump(d) - hump(d, -5), None, "holds"),
        ("SS-3", lambda d: 0.5 * hump(d) - 2 * hump(d, -5), None, "fails"),
        ("SS-3", lambda d: 2 * hump(d, 40) - hump(d, -5), None, "fails"),
        ("SS-4", lambda d: hump(d) - hump(d, -5), wave, "holds"),
        ("SS-4", lambda d: hump(d) - hump(d, -5), lambda d: wave(d) + 0.2, "fails"),
        ("SS-4", lambda d: hump(d) - hump(d, -5), lambda d: wave(d) - 0.2, "fails"),
    ],
    ids=["peak", "low peak", "peak elsewhere", "zero sum", "sum above", "sum below"],
)
def test_each_clause_of_a_scan_verdict_can_fail_alone(
    study: ModuleType, key: str, profile: Profile, equal_part: Profile | None, verdict: str
) -> None:
    equal(study.verdicts(*scan(profile, equal_part))[key], verdict)


def tables_of(changes: dict[tuple[int, int], tuple[float, float]], uneven: float = 3.0) -> tuple[Any, np.ndarray]:
    """Tables of unit errors with a common value and a source share per (remedy, window) and tracks that differ."""
    time = np.r_[np.arange(60) / 4, 20 + np.arange(60) / 4]
    tables = np.zeros((86, 3, 2, 120, 2))
    tables[..., 1] = 1.0
    tables[:, :, 1, :, 0] = 0.91
    ramp = np.tile(np.linspace(-uneven, uneven, 42), 2)
    tables[1:85, :, :, 60:70, 0] += ramp[:, None, None, None]
    for (remedy, inside), (value, share) in changes.items():
        span = slice(60, 70) if inside else np.r_[0:60, 70:120]
        tables[:, remedy, :, span, 0] += value
        tables[:, remedy, 1, span, 0] -= 0.91 * (1 - share)
    return tables, time


BIASED = {(0, 1): (-60.0, 1.0)}


@pytest.mark.parametrize(
    ("key", "changes", "verdict"),
    [
        ("RM-1", BIASED, "holds"),
        ("RM-1", {(0, 1): (-30.0, 1.0), (1, 1): (-2.5, 1.0)}, "holds"),
        ("RM-1", {(0, 1): (-60.0, 1.0), (1, 1): (-4.5, 1.0)}, "fails"),
        ("RM-1", {(0, 1): (-4.0, 1.0), (1, 1): (-2.0, 1.0)}, "fails"),
        ("RM-2", BIASED, "holds"),
        ("RM-2", {(0, 1): (-60.0, 1.0), (1, 0): (0.0, 0.8)}, "fails"),
        ("RM-3", BIASED, "holds"),
        ("RM-3", {(0, 1): (-60.0, 1.0), (0, 0): (0.4, 1.0)}, "fails"),
    ],
    ids=["bias gone", "a tenth", "over the screen", "half left", "source kept", "source lost", "quiet", "still biased"],
)
def test_each_clause_of_a_remedy_can_fail_alone(
    study: ModuleType, key: str, changes: dict[tuple[int, int], tuple[float, float]], verdict: str
) -> None:
    equal(study.remedy_verdicts(*tables_of(changes))[key], verdict)


def test_the_source_loses_signal_by_a_larger_error_and_flux_by_a_smaller_amplitude(study: ModuleType) -> None:
    tables, time = tables_of(BIASED)
    tables[:, 1, 1, :, 0] *= 0.85
    tables[:, 1, ..., 1] *= 0.7
    got = study.remedy_verdicts(tables, time)
    equal((got["remedies"]["columns"]["snr_kept"] > 0.9, got["RM-2"]), (True, "fails"))
    tables, time = tables_of(BIASED)
    tables[:, 1, ..., 1] *= 1.4
    got = study.remedy_verdicts(tables, time)
    equal((got["remedies"]["columns"]["source_flux_share"], got["RM-2"]), (1.0, "fails"))


def test_a_drop_of_most_bins_costs_the_source(study: ModuleType) -> None:
    tables, time = tables_of(BIASED)
    tables[:, :, :, 70:, 0] = np.nan
    tables[:, :, :, :25, 0] = np.nan
    equal(study.remedy_verdicts(tables, time)["RM-3"], "fails")


@pytest.mark.parametrize(("value", "verdict"), [(1.0, "holds"), (6.0, "fails"), (-6.0, "fails")])
def test_a_far_field_fails_on_either_side(study: ModuleType, value: float, verdict: str) -> None:
    bright = {"bins": {"0": {"raw_columns": [400.0] * 61}}}
    equal(study.far_verdict(*tables_of({(0, 1): (value, 1.0)}), bright)["SS-5"], verdict)


def noisy(inside: float, outside: float = 1.0, after: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Offset tracks whose amplitudes scatter by the given multiples of a unit error."""
    tables, time = tables_of({}, uneven=0.0)
    # A Weyl sequence in the square of the track number, through the inverse of the normal distribution.
    track, bin_number = np.arange(1, 85)[:, None], np.arange(1, 121)[None, :]
    uniform = np.modf(track**2 * bin_number * np.sqrt(2) + track * np.sqrt(3 * bin_number + 1) + 0.5)[0]
    normal = np.vectorize(NormalDist().inv_cdf)(np.clip(uniform, 1e-6, 1 - 1e-6))
    size = np.full(120, outside)
    size[60:70] = inside
    size[70:80] = after
    tables[1:85, :, :, :, 0] += (normal * size)[:, None, None, :]
    return tables, time


def test_scaling_by_the_offset_tracks_beats_a_dropped_window(study: ModuleType) -> None:
    tables, time = noisy(20.0, after=8.0)
    got = study.remedy_verdicts(tables, time)
    equal((got["RM-4"], study.track_windows(tables, time)["SS-8"]), ("holds", "holds"))
    # Noise in the window alone leaves nothing to gain over the drop; a mild one gains under twice the plain contrast.
    equal(study.remedy_verdicts(*noisy(20.0))["RM-4"], "fails")
    mild = study.remedy_verdicts(*noisy(2.0, after=2.5))
    contrast = {name: row["source_over_scatter"] for name, row in mild["remedies"].items()}
    equal((contrast["scaled"] > contrast["drop"], mild["RM-4"]), (True, "fails"))
    calm, time = noisy(1.0)
    equal((study.remedy_verdicts(calm, time)["RM-4"], study.track_windows(calm, time)["SS-8"]), ("fails", "fails"))
    loud, time = noisy(20.0, 1.5)
    equal(study.track_windows(loud, time)["SS-8"], "fails")
    equal(study.track_windows(*noisy(20.0, 0.5))["SS-8"], "fails")
    shifted, time = noisy(20.0, after=8.0)
    shifted[:, 0, :, :, 0] += 0.4
    equal(study.remedy_verdicts(shifted, time)["RM-4"], "fails")


def test_structure_repeats_from_bin_to_bin_and_noise_does_not(study: ModuleType) -> None:
    tables, time = noisy(20.0)
    noise = study.track_windows(tables, time)["bins_alike"]
    tables[1:85, 0, 0, 60:70, 0] = 20 * np.sin(np.arange(84))[:, None] * np.linspace(3, 1, 10)
    structure = study.track_windows(tables, time)["bins_alike"]
    equal(structure["after_the_gap"], {"1": 1.0, "2": 1.0, "4": 1.0, "8": 1.0})
    equal((abs(noise["after_the_gap"]["1"]) < 0.3, structure["quiet"] == noise["quiet"]), (True, True))


def test_bins_are_compared_by_their_distance_where_every_track_has_a_fit(study: ModuleType) -> None:
    turning = np.sin(2 * np.pi * np.arange(84)[:, None] * 5 / 84 + np.arange(12) / 2)
    got = study.repeats(turning, 0, 12)
    equal((got["1"] > 0.8, 0.4 < got["2"] < 0.7, got["4"] < -0.3), (True, True, True))
    gap = np.repeat(np.arange(84.0)[:, None], 3, axis=1)
    gap[:40, 1] = np.nan
    equal(study.repeats(gap, 0, 3), {"1": None, "2": 1.0, "4": None, "8": None})


def test_tied_and_constant_bins_carry_no_invented_order(study: ModuleType) -> None:
    constant = np.zeros((84, 3))
    equal(study.repeats(constant, 0, 3), {"1": None, "2": None, "4": None, "8": None})
    halves = np.stack([np.arange(84) >= 42, np.arange(84) % 42 >= 21], axis=1).astype(float)
    equal(study.repeats(halves, 0, 2)["1"], 0.0)


def test_a_field_without_a_bias_keeps_its_other_scores(study: ModuleType) -> None:
    tables, time = tables_of({}, uneven=0.0)
    got = study.remedy_verdicts(tables, time)
    equal((got["RM-1"], got["remedies"]["drop"]["bias_left"]), ("no test", None))
    equal(got["remedies"]["none"]["source_snr"] > 0, True)


def test_a_short_window_gives_no_verdict(study: ModuleType) -> None:
    tables, time = noisy(20.0)
    with pytest.raises(ValueError, match="has no ratio"):
        study.track_windows(tables[..., :65, :], time[:65])
    equal(study.track_windows(tables[..., :70, :], time[:70])["SS-8"], "holds")


@pytest.mark.parametrize("bins", [slice(60, 61), np.r_[0:60, 70:120]], ids=["a bin after the gap", "every other bin"])
def test_a_missing_ratio_gives_no_verdict(study: ModuleType, bins: Any) -> None:
    tables, time = noisy(20.0)
    tables[:, :, :, bins, 0] = np.nan
    with pytest.raises(ValueError, match="has no ratio"):
        study.track_windows(tables, time)


@pytest.mark.parametrize(
    ("inside", "outside", "verdict"),
    [(3.0, 1.0, "holds"), (2.99, 1.0, "fails"), (3.0, 0.9, "holds"), (3.0, 1.1, "holds"), (3.0, 1.11, "fails")],
)
def test_the_bounds_of_the_ratio_belong_to_the_prediction(
    study: ModuleType, monkeypatch: pytest.MonkeyPatch, inside: float, outside: float, verdict: str
) -> None:
    tables, time = noisy(1.0)
    ratios = np.r_[np.full(60, outside), np.full(10, inside), np.full(50, outside)]
    monkeypatch.setattr(study, "error_ratios", lambda offsets, least=1.0: ratios)
    equal(study.track_windows(tables, time)["SS-8"], verdict)


def test_scaling_leaves_a_bias_that_all_tracks_share(study: ModuleType) -> None:
    tables, time = noisy(4.0)
    tables[1:85, 0, :, 60:70, 0] -= 80
    got = study.remedy_verdicts(tables, time)
    equal((got["RM-4"], got["remedies"]["scaled"]["offset_median"] < -3), ("fails", True))


def test_a_track_takes_its_errors_from_the_other_side(study: ModuleType) -> None:
    tables, time = noisy(1.0)
    tables[1:43, 0, 0, 62, 0] *= 50
    equal(list(study.track_windows(tables, time)["bins_above_outside"]), [])
    tables[1:85, 0, 0, 75, 0] *= 9
    equal(list(study.track_windows(tables, time)["bins_above_outside"]), ["15"])
    got = study.scaled(tables)[:, 0, 62, 1]
    equal((bool(got[1:43].max() < 4), bool(got[43:85].min() > 400)), (True, True))
    equal(study.scaled(tables)[:, 0, :, 1].min(), 1.0)


def test_pairs_of_tracks_stay_on_one_side_of_the_path(study: ModuleType) -> None:
    tables, time = tables_of({}, uneven=0.0)
    side = np.r_[np.zeros(42), np.full(42, 9.0)] + 0.1 * (-1.0) ** np.arange(84)
    tables[1:85, 0, 0, 60:70, 0] = side[:, None]
    # Across the path one pair of 83 would join the two levels and lower the correlation at one place apart.
    pairs = np.r_[side[:41], side[42:83]], np.r_[side[1:42], side[43:]]
    got = study.track_windows(tables, time)["correlation_by_tracks_apart"]["1"]
    equal(got, study.sd.rounded(np.corrcoef(*pairs)[0, 1]))


@pytest.mark.audit
@pytest.mark.parametrize("number", ["01", "02", "03"])
def test_the_scan_verdicts_replay(study: ModuleType, number: str) -> None:
    with np.load(RECORDS / f"scan-{number}.npz") as data:
        got = study.verdicts(data["fits"], data["shifts"], data["columns"])
    equal(text(got), (RECORDS / f"scan-{number}.json").read_text())
    raw = study.sd.raw_share(json.loads((RECORDS / f"columns-{number}.json").read_text()))
    equal(text(raw), (RECORDS / f"raw-{number}.json").read_text())


@pytest.mark.audit
@pytest.mark.parametrize("name", ["read", "far1", "02", "03", "04"])
def test_the_remedy_and_track_records_replay(study: ModuleType, name: str) -> None:
    with np.load(RECORDS / f"remedies-{name}.npz") as data:
        tables, time = data["tables"], data["time"]
    equal(text(study.remedy_verdicts(tables, time)), (RECORDS / f"remedies-{name}.json").read_text())
    equal(text(study.track_windows(tables, time)), (RECORDS / f"tracks-{name}.json").read_text())
    if name == "far1":
        profile = json.loads((RECORDS / "columns-far1.json").read_text())
        equal(text(study.far_verdict(tables, time, profile)), (RECORDS / "far1.json").read_text())


@pytest.mark.audit
@pytest.mark.parametrize("number", ["02", "03"])
def test_the_profile_matches_replay(study: ModuleType, number: str) -> None:
    names = ("scan-01", f"scan-{number}", f"columns-{number}")
    records = [json.loads((RECORDS / f"{name}.json").read_text()) for name in names]
    equal(text(study.band_match(*records)), (RECORDS / f"match-01-{number}.json").read_text())
