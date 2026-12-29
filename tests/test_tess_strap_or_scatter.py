"""The strap or scatter study: its self-test, and the replay of its records on demand."""

import importlib.util
import json
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pytest
from numpy.testing import assert_equal as equal

FOLDER = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"
RECORDS = FOLDER / "strap-or-scatter"


@pytest.fixture(scope="module")
def study() -> ModuleType:
    sys.path.insert(0, str(FOLDER))
    spec = importlib.util.spec_from_file_location("strap_or_scatter", FOLDER / "strap_or_scatter.py")
    if spec is None or spec.loader is None:
        raise ImportError("strap_or_scatter.py")
    module = importlib.util.module_from_spec(spec)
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
    def record(group: int, shape: Profile) -> dict[str, Any]:
        d = np.arange(-65.0, 61.0)
        scores = shape(d) + 0.01 * np.sin(1.7 * d)
        rows = {str(k): [group + x, y] for k, (x, y) in enumerate(zip(d.tolist(), scores.tolist(), strict=True))}
        return {"strap_group": [group, group + 9], "positions": rows}

    equal(study.band_match(record(973, hump), record(1195, profile))["SS-7"], verdict)


def test_a_far_position_keeps_every_track_and_bin_from_every_strap(study: ModuleType) -> None:
    shifts = np.array(study.SHIFTS)
    columns = np.linspace(960, 968, 84)[:, None] - 0.33 * np.arange(20)
    got = study.verdicts(np.ones((len(shifts), 84, 20, 3)) + shifts[:, None, None, None] % 7, shifts, columns)
    centers = columns[:, :10].ravel() + shifts[:, None]
    far = np.array([min(study.sd.strap_distance(c)[0] for c in (*row[::9], row.min(), row.max())) for row in centers])
    sides = {"below": centers.max(axis=1) < 973, "above": centers.min(axis=1) > 982}
    equal(got["far_positions"], {name: int((side & (far >= study.FAR)).sum()) for name, side in sides.items()})


@pytest.mark.audit
@pytest.mark.parametrize("number", ["01", "02", "03"])
def test_the_scan_verdicts_replay(study: ModuleType, number: str) -> None:
    with np.load(RECORDS / f"scan-{number}.npz") as data:
        got = study.verdicts(data["fits"], data["shifts"], data["columns"])
    equal(text(got), (RECORDS / f"scan-{number}.json").read_text())
    raw = study.sd.raw_share(json.loads((RECORDS / f"columns-{number}.json").read_text()))
    equal(text(raw), (RECORDS / f"raw-{number}.json").read_text())


@pytest.mark.audit
@pytest.mark.parametrize("name", ["read", "far1", "02", "03"])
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
    first, second = (json.loads((RECORDS / f"scan-{n}.json").read_text()) for n in ("01", number))
    equal(text(study.band_match(first, second)), (RECORDS / f"match-01-{number}.json").read_text())
