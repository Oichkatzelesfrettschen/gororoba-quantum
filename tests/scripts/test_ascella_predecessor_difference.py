"""Bounded checks of the job-difference record: the statistics on small tables, and mutated records."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import ascella_predecessor_difference as record  # noqa: E402

RECORD = ROOT / "docs/evidence/ascella-associator-predecessor/job-difference.json"
SCATTER = ("target_settings_pooled", "scatter_of_single_runs")


def retained() -> dict[str, Any]:
    return dict(json.loads(RECORD.read_text(encoding="utf-8")))


def test_validate_accepts_the_retained_record() -> None:
    record.validate(retained())


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("verdicts", "D4"), True),
        (("dark_count_model", "two_photon_held_out", "window_ns_by_mode", "9"), 75.0),
        (("dark_count_model", "predecessor_jobs_fitted", "deviance"), 150.0),
        (("difference", "predecessor focal", "chi2"), 90.0),
        (("difference", "target focal", "chi2"), 400.0),
        (("visibility", "shift"), 0.0083),
        (("intermittence", "same_settings_two_jobs", "spearman"), 0.9),
        (("intermittence", "clicks_per_million_shots", record.PREDECESSOR[1], "after", "ratio"), 1.1),
        (("intermittence", "clicks_per_million_shots", record.PREDECESSOR[0], "before", "ratio"), 2.0),
        (("intermittence", "clicks_modes_8_to_10", record.TWO_PHOTON[2], "dispersion_by_mode", "9"), 9.0),
        (("target_settings_pooled", "with_a_common_shift", "likelihood_ratio"), 60.0),
        (("target_settings_pooled", "one_distribution", "likelihood_ratio"), 20.0),
        (("target_settings_pooled", "with_a_common_shift", "shift"), 0.05),
        (("target_settings_pooled", "with_a_common_shift", "freedom"), 30),
        (("target_settings_pooled", "with_a_shift_for_each_setting", "likelihood_ratio"), 18.0),
        (("target_settings_pooled", "with_a_shift_for_each_setting", "shifts", "control Lab"), -0.02),
        (("visibility", "by_setting", record.PREDECESSOR[0], "chi2"), 3.0),
        (("dark_count_model", "two_photon_held_out", "window_ns_by_mode_two_clicks_only", "8"), 100.0),
        (("intermittence", "target_level_in_the_repeat", "trend", "deviance"), 15.0),
        (("exact_repeats_inside_a_job", record.PREDECESSOR[0], "target", "chi2"), 5.0),
        (("visibility", "likelihood_ratio_of_the_shift"), 1_000_000.0),
        ((*SCATTER, "between_jobs_with_the_common_shift", "likelihood_ratio"), 20.0),
        ((*SCATTER, "between_jobs_with_the_common_shift", "likelihood_ratio"), 1_000_000.0),
        ((*SCATTER, "inside_a_job", "likelihood_ratio"), 120.0),
        (("intermittence", "swapped_roles", record.PREDECESSOR[1], "from_the_step", "p"), 0.4),
    ],
)
def test_validate_rejects_a_changed_value(path: tuple[str, ...], value: object) -> None:
    mutant = copy.deepcopy(retained())
    target = mutant
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    with pytest.raises(RuntimeError):
        record.validate(mutant)


def test_statistics_on_small_tables() -> None:
    if record.pearson([[10, 20], [20, 40]]) != (0.0, 1):
        raise AssertionError("proportional rows are homogeneous")
    if abs(record.leakage([50], [1000], [0.02]) - 0.03) > 1e-9:
        raise AssertionError("the leakage is the rate above the offset")
