"""The propagator comparison sees planted errors, and its record keeps the committed thresholds."""

from __future__ import annotations

import importlib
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


@pytest.mark.parametrize("helper_first", [False, True])
def test_the_integrator_is_the_package_and_never_the_helper_of_the_same_name(
    helper_first: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    helper = str(pm.ROOT / "gororoba_quantum")
    monkeypatch.syspath_prepend(helper)
    # Recorded first, so that later tests find sys.modules as it was.
    monkeypatch.setitem(sys.modules, "rebound", pm)
    del sys.modules["rebound"]
    if helper_first:
        require(not hasattr(importlib.import_module("rebound"), "Simulation"), "the helper is not first on the path")
    try:
        module = pm.integrator()
    except ModuleNotFoundError as error:
        require(error.name == "rebound", f"a module other than REBOUND is missing: {error.name}")
        pytest.skip("REBOUND is not installed")
    require(hasattr(module, "Simulation"), "hasattr(module, 'Simulation')")


def test_the_record_holds_the_predictions() -> None:
    record = json.loads((HERE / "propagator-models.json").read_text())
    require(max(record["solver_px"].values()) <= 1e-3, "max(record['solver_px'].values()) <= 1e-3")
    require(max(record["solver_px"].values()) < 1e-9, "RESULT.md states an agreement to 1e-9 pixel")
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
    grid = record["exploratory"]["ccd3_grid"]
    require(grid["admitted"] > 400, "the admission rule leaves too few orbits to test")
    for name in ("orbit_from_center_s19_px", "member_from_center_s19_px"):
        require(all(x[name] <= 1 + 1e-6 for x in grid["worst"]), f"{name}: a track outside the family is counted")
    require(all(row["fit_bound"] for row in record["models"]), "a fit left the bound family")
    # Nearly all of each box is matched, and one edge at the inward escape limit is not.
    for name, sample in record["exploratory"]["even_sample"].items():
        require(sample["orbits"] > 1000 and sample["largest_px"] < 0.5, f"{name}: the even sample has moved")
    edges = record["exploratory"]["edges"]
    limit = {x["family"]: x["best_member_px"] for x in edges if x["unit"][3] == -1}
    inside = [x["best_member_px"] for x in edges if x["unit"][3] == -0.9]
    require(limit["ccd4"] > 2.7 and limit["ccd3"] > 2.2, "the failure at the escape limit is gone")
    require(max(inside) < 0.25, "the edge fails inside the limit too")
    for name, face in record["exploratory"]["inward_limit"].items():
        worst = [x for x in face["worst"] if x["best_member_px"] > 1]
        require(len(worst) == round(face["share_above_px"]["1.0"] * face["orbits"]) > 0, f"{name}: rows are missing")
        require(all(x["unit"][1] == 1 for x in worst), f"{name}: a miss above 1 pixel lies off the eastward edge")
    require(
        all(x["orbit_from_center_s19_px"] <= 1 + 1e-6 for x in record["exploratory"]["inward_limit"]["ccd3"]["worst"]),
        "the limit face counts an orbit that the CCD 3 family does not admit",
    )
    require(record["ephemeris_arcsec_at_30_au"] < 0.01, "record['ephemeris_arcsec_at_30_au'] < 0.01")


def test_an_extraction_that_leaves_a_helper_out_is_refused(tmp_path: Path) -> None:
    source = tmp_path / "solver.py"
    source.write_text("def helper(x):\n    return x\n\n\ndef solve(x):\n    return helper(x) if x < 0 else x\n")
    require(pm.functions(source, ("helper", "solve"), {})["solve"](-1) == -1, "a complete extraction fails")
    with pytest.raises(ValueError, match="helper"):
        pm.functions(source, ("solve",), {})
