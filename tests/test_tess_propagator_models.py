"""The propagator comparison sees planted errors, and its record keeps the committed thresholds."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/propagator-models"
sys.path.insert(0, str(HERE))
import propagator_models as pm  # noqa: E402


def require(holds: bool, message: str) -> None:
    if not holds:
        pytest.fail(message)


def test_the_comparison_sees_a_planted_error_and_recovers_its_own_family() -> None:
    pytest.importorskip("mpmath")
    pm.self_test()


def test_every_retained_solver_agrees_with_the_exact_orbit() -> None:
    pytest.importorskip("mpmath")
    state = pm.start_states(np.array([-0.2, 0.9, 0.4]))[3]
    require(max(pm.solver_task(state).values()) < 1e-3, "max(pm.solver_task(state).values()) < 1e-3")


def test_the_integrator_is_the_package_and_never_the_helper_of_the_same_name() -> None:
    try:
        module = pm.integrator()
    except ImportError:
        pytest.skip("REBOUND is not installed")
    require(hasattr(module, "Simulation"), "hasattr(module, 'Simulation')")


def test_the_record_holds_the_predictions() -> None:
    record = json.loads((HERE / "propagator-models.json").read_text())
    require(max(record["solver_px"].values()) <= 1e-3, "max(record['solver_px'].values()) <= 1e-3")
    near = [row for row in record["models"] if row["distance_au"] == 36.3]
    require(len(near) == 3, "len(near) == 3")
    for row in near:
        require(0.5 <= row["raw_heliocentric_px"]["73"] <= 3, "0.5 <= row['raw_heliocentric_px']['73'] <= 3")
        require(
            row["raw_barycentric_px"]["73"] <= 0.1 * row["raw_heliocentric_px"]["73"],
            "row['raw_barycentric_px']['73'] <= 0.1 * row['raw_heliocentr",
        )
    for row in [*record["models"], record["known_body"]]:
        require(max(row["absorbed_px"].values()) <= 0.5, "max(row['absorbed_px'].values()) <= 0.5")
        require(abs(row["distance_shift_percent"]) <= 1, "abs(row['distance_shift_percent']) <= 1")
    require(max(row["sun_control_au"] for row in record["models"]) < 1e-4, "the integrated Sun leaves DE440s")
    corners = {x["family"]: 0.0 for x in record["exploratory"]["box_points"]}
    for x in record["exploratory"]["box_points"]:
        corners[x["family"]] = max(corners[x["family"]], x["best_member_px"])
    require(corners["ccd4"] > 0.5 and corners["ccd3"] > 1, "the record no longer shows the edge that the family misses")
    require(record["ephemeris_arcsec_at_30_au"] < 0.01, "record['ephemeris_arcsec_at_30_au'] < 0.01")
