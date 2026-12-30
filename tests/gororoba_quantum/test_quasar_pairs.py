"""The quasar redshift error of docs/evidence/spectra-layers/quasar_pairs.py: misfit, model, selection and gate."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("specutils")

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "docs" / "evidence" / "spectra-layers"), str(ROOT / "gororoba_quantum")]
import quasar_pairs as study_errors  # noqa: E402

from spectra import calibration  # noqa: E402
from spectra.record import LOG_STEP, make_record  # noqa: E402
from spectra.redshift import Fit, Template, fit_template  # noqa: E402

MODEL = calibration.Calibration(
    detect={"QSO": 1.0},
    offsets={"a": (0.0, 30.0), "b": (0.0, 40.0)},
    unmeasured={"QSO": 96.0},
    scale={"QSO": 1.9},
    floor={"QSO": 5.0},
)


def require(held: bool) -> None:
    if not held:
        raise AssertionError("the model does not do what this line states")


def test_misfit_is_the_noise_beyond_its_stated_variance() -> None:
    grid = 3.3 + LOG_STEP * np.arange(1500)
    template = Template("t", "QSO", grid, np.exp(-0.5 * ((grid - 3.37) / 0.001) ** 2) + 0.01)
    loglam = 3.6 + LOG_STEP * np.arange(600)
    lag = 2650
    signal = 5.0 * np.interp(loglam - lag * LOG_STEP, grid, template.flux)
    # Alternating residuals of 2 stated errors: no cubic or template absorbs them, so chi-square per pixel is 4.
    sigma = 0.01
    flux = signal + 2 * sigma * (-1.0) ** np.arange(600)
    record = make_record(loglam, flux, np.full(600, sigma**-2))
    fit = fit_template(record, template)
    found = study_errors.misfit(record, template, fit)
    require(found == pytest.approx(4.0, rel=0.05))
    # A misfit that leaves the template out of the model reports the line itself as noise.
    without = study_errors.misfit(record, template, Fit("t", "QSO", 0.0, fit.z, fit.z_error))
    require(without > 2 * found)


def test_the_random_part_grows_with_the_misfit_and_the_shared_part_cancels_in_one_template() -> None:
    first = Fit("a", "QSO", 500.0, 2.0, 3e-4)
    second = Fit("b", "QSO", 500.0, 2.0, 3e-4)
    one, four = (study_errors.stated(first, chi, MODEL) for chi in (1.0, 4.0))
    require(four.random == pytest.approx(2 * one.random))
    require(one.common == pytest.approx(float(np.hypot(30.0, study_errors.MISMATCH_KMS))))
    other = study_errors.stated(second, 1.0, MODEL)
    same = study_errors.difference(one, one, True, 2.0)[1]
    switched = study_errors.difference(one, other, False, 2.0)[1]
    require(same == pytest.approx(float(np.sqrt(2) * one.random)))
    require(switched**2 == pytest.approx(same**2 + one.common**2 + other.common**2))
    # The wrong model that adds the shared part to every pair is told apart by the one-template pair.
    require(study_errors.difference(one, one, False, 2.0)[1] > 2 * same)
    with pytest.raises(ValueError, match="no error model"):
        study_errors.stated_by("other", first, 1.0, MODEL)


def test_the_stated_error_holds_68_percent_under_the_law() -> None:
    factor = study_errors.half_width_factor()
    core = study_errors.study.CORE

    def held(width: float) -> float:
        from math import erf, sqrt

        return core * erf(width / sqrt(2)) + (1 - core) * erf(width / 5 / sqrt(2))

    require(held(factor) == pytest.approx(study_errors.ONE_SIGMA_SHARE))
    # The core width alone, the error of the earlier model, holds 63 percent.
    require(held(1.0) == pytest.approx(0.630, abs=1e-3))


def pair(obj: str, plate: int, ra: float) -> list[dict]:
    base = {"class": "QSO", "signal": "", "object": obj, "z": 1.0, "z_err": 0.0, "sn": 5.0, "ra": ra}
    return [base | {"set": "pair_test", "plate": plate, "mjd": mjd, "fiber": 1} for mjd in (1, 2)]


def test_fresh_pairs_share_no_object_spectrum_or_position(monkeypatch: pytest.MonkeyPatch) -> None:
    candidates = [pair("used", 10, 1.0), pair("twice", 11, 2.0), pair("near", 12, 3.0), pair("far", 13, 4.0)]
    candidates.insert(2, pair("twice", 14, 5.0))
    candidates.append(pair("spectrum", 15, 6.0))
    taken = {(15, 1, 1)}
    monkeypatch.setattr(study_errors, "used_before", lambda: (set(taken), {"used"}, [(3.0, 0.0)]))
    monkeypatch.setattr(study_errors, "ranked_pairs", lambda counts: candidates)
    where = {p[0]["object"]: [(p[0]["ra"], 0.0)] for p in candidates}
    monkeypatch.setattr(study_errors, "positions", lambda objects: where)
    counts: dict = {}
    rows = study_errors.fresh_pairs(counts, size=2)
    require([r["object"] for r in rows] == ["twice", "twice", "far", "far"])
    require({r["set"] for r in rows} == {"pair_fresh"})
    require(counts["fresh"]["skipped"] == {"object or spectrum": 2, "position": 1})
    with pytest.raises(SystemExit, match="fresh pairs of 3"):
        study_errors.fresh_pairs({}, size=3)


def test_the_replay_must_return_the_pairs_already_taken(monkeypatch: pytest.MonkeyPatch) -> None:
    taken = pair("old", 1, 0.0)
    monkeypatch.setattr(study_errors.study, "catalog", lambda stage: taken if stage == "test" else [])
    monkeypatch.setattr(study_errors.study, "earlier_rows", lambda: [])
    answer = taken + pair("new", 2, 0.0)
    monkeypatch.setattr(study_errors.study, "select_pairs", lambda kind, used, counts: answer)
    require([p[0]["object"] for p in study_errors.ranked_pairs({})] == ["new"])
    answer = pair("new", 2, 0.0) + taken
    with pytest.raises(SystemExit, match="first selection again"):
        study_errors.ranked_pairs({})


def git(root: Path, *words: str) -> None:
    who = ["-c", "user.name=test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false"]
    subprocess.run(["git", "-C", str(root), *who, *words], check=True, capture_output=True)


def test_the_gate_refuses_a_prediction_that_is_not_committed_as_it_stands(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q")
    path = tmp_path / "predictions.md"
    path.write_text("68 percent\n")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "start", "--no-verify")
    with pytest.raises(SystemExit, match="not committed"):
        study_errors.committed(tmp_path, [path])
    git(tmp_path, "add", "predictions.md")
    git(tmp_path, "commit", "-q", "-m", "prediction", "--no-verify")
    study_errors.committed(tmp_path, [path])
    path.write_text("90 percent\n")
    with pytest.raises(SystemExit, match="differs from HEAD"):
        study_errors.committed(tmp_path, [path])


@pytest.mark.parametrize("action", ["select", "fetch"])
def test_select_and_fetch_call_the_gate_before_any_read(action: str, monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*more: Path) -> None:
        raise SystemExit(f"refused {[p.name for p in more]}")

    def forbidden(*args: object) -> None:
        raise AssertionError("read before the gate")

    monkeypatch.setattr(study_errors, "gate", refuse)
    monkeypatch.setattr(study_errors.study, "query", forbidden)
    monkeypatch.setattr(study_errors.study, "fetch_one", forbidden)
    # fetch also asks for the committed catalog rows.
    wanted = "refused \\[\\]" if action == "select" else "refused \\['quasar-pairs-rows.tsv'\\]"
    with pytest.raises(SystemExit, match=wanted):
        study_errors.select() if action == "select" else study_errors.fetch(Path("unused"))


def test_the_fresh_pairs_choose_the_error_in_use() -> None:
    record = json.loads(study_errors.RESULT.read_text())
    require(study_errors.evaluate() == record)
    require(study_errors.choice(record["models"]) == "constant")
    fit = Fit("spDR2-029", "QSO", 500.0, 2.0, 3e-4)
    used, model = calibration.stated(fit), study_errors.old_model()
    asked = study_errors.stated_by("constant", fit, 1.0, model)
    require(used.z == asked.z)
    require(used.random == pytest.approx(asked.random) and used.common == pytest.approx(asked.common))
    # The present error, and one without the scatter against the template, are smaller.
    require(used.velocity_error > 1.1 * calibration.stated(fit, model).velocity_error)


def test_the_adoption_rule_follows_each_item() -> None:
    cell = {"n": 100, "within_1": 68}
    good = {"all": cell, "one_template": cell, "one_template_low_misfit": cell, "log_likelihood_mixture": -10.0}
    low = good | {"all": {"n": 100, "within_1": 58}}
    models = {"new": good, "constant": good | {"log_likelihood_mixture": -12.0}, "old": low}
    require(study_errors.choice(models) == "new")
    require(study_errors.choice(models | {"constant": good | {"log_likelihood_mixture": -9.0}}) == "constant")
    require(study_errors.choice(models | {"old": good}) == "constant")
    require(study_errors.choice(models | {"new": low, "constant": low}) == "old")
    for group, share in (("one_template", 61), ("one_template", 79), ("one_template_low_misfit", 51), ("all", 77)):
        broken = good | {group: {"n": 100, "within_1": share}}
        require(study_errors.choice(models | {"new": broken}) == "constant")
    for share in (60, 77):
        broken = good | {"all": {"n": 100, "within_1": share}}
        require(study_errors.choice(models | {"new": low, "constant": broken}) == "old")


def test_the_shared_term_falls_only_when_both_models_fail() -> None:
    models = json.loads(study_errors.RESULT.read_text())["models"]
    record = json.loads(study_errors.QSO_DETECT_RECORD.read_text())
    for name in ("new", "constant"):
        changed = models | {name: models[name] | {"two_templates": {"n": 39, "within_1": 0}}}
        require(study_errors.adopted(record, changed)["mismatch_kms"] == {"QSO": study_errors.MISMATCH_KMS})


@pytest.mark.parametrize(("inside", "count", "ships"), [(23, 39, True), (0, 39, False), (39, 39, False), (0, 29, True)])
def test_the_pairs_of_two_templates_can_stop_the_adoption(inside: int, count: int, ships: bool) -> None:
    models = json.loads(study_errors.RESULT.read_text())["models"]
    cell = {"n": count, "within_1": inside}
    changed = models | {name: models[name] | {"two_templates": cell} for name in ("new", "constant")}
    record = json.loads(study_errors.QSO_DETECT_RECORD.read_text())
    if ships:
        require(study_errors.adopted(record, changed)["mismatch_kms"] == {"QSO": study_errors.MISMATCH_KMS})
    else:
        with pytest.raises(SystemExit, match="item Y"):
            study_errors.adopted(record, changed)
