"""Analytic generalized least squares limits and missing-data rank resolution."""

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "gororoba_quantum"), str(ROOT / "docs/evidence/tess-tglc-star-model/survey-response")]
import outer_controls as outer  # noqa: E402
import partial_tracks as partial  # noqa: E402
import score_cache  # noqa: E402
import score_sweep  # noqa: E402
import site_selection  # noqa: E402

from tess import linear_response as lr  # noqa: E402


def test_common_noise_floor_and_exact_projection():
    ones = np.ones((4, 1))
    cov = np.eye(4) + 2 * np.ones((4, 4))
    baseline = lr.fit(3 * ones, ones, cov)
    np.testing.assert_allclose(baseline["flux"], 3)
    np.testing.assert_allclose(baseline["error"], 1.5)
    p = np.arange(4.0)[:, None]
    projected = lr.fit(7 * p + 9, p, cov, np.hstack([ones, ones]))
    np.testing.assert_allclose(projected["flux"], 7)
    np.testing.assert_allclose(projected["error"], 1 / np.sqrt(5))
    np.testing.assert_equal(projected["nuisance_rank"] == 1, True)
    np.testing.assert_equal(0 < projected["transfer"][0] < 1, True)
    with pytest.raises(ValueError, match="unidentifiable"):
        lr.fit(ones, ones, cov, ones)
    with pytest.raises(np.linalg.LinAlgError):
        lr.fit(ones, ones, np.ones((4, 4)))
    cov[0, 1] += 1
    with pytest.raises(ValueError, match="asymmetric"):
        lr.fit(ones, ones, cov)


def test_grouping_and_out_of_sample_changes():
    x = np.repeat(np.arange(-80, 81, 10), 17)
    series = np.sin(np.arange(len(x)))
    images = np.stack([(series, np.ones(len(x)))] * 2)
    observed, _ = lr.calibrate(images, [1, 1], x)
    distinct, _ = lr.calibrate(images, [1, 2], x)
    np.testing.assert_equal(observed["block"] == observed["full"], True)
    np.testing.assert_equal(distinct["block"] == distinct["diagonal"], True)
    images[:, 0, x > 10] *= 2
    louder, _ = lr.calibrate(images, [1, 1], x)
    np.testing.assert_equal(louder["block"]["error"] == observed["block"]["error"], True)
    np.testing.assert_allclose(louder["block"]["variance"], 4 * observed["block"]["variance"])


def test_power_at_exact_boundary_and_masked_tracks():
    for n, a in [(19, 0.05), (99, 0.01), (999, 0.001), (9999, 0.0001)]:
        x = np.array([0] + [16] * n)
        count = np.full(len(x), 10)
        np.testing.assert_equal(a in partial.preflight(count, x)[-1][0]["attainable"], True)
        count[-1] = 7
        np.testing.assert_equal(a not in partial.preflight(count, x)[-1][0]["attainable"], True)
    x = np.array([0] + [-16] * 100 + [16] * 100 + [24] * 100)
    data = np.sin(np.arange(3010).reshape(10, 301))
    data[:3, 101:201] = np.nan
    data[:6, -1] = np.nan
    result = partial.partial(data, x)
    np.testing.assert_equal(result["eligible"] == 199 and result["complete"] == 99, True)
    np.testing.assert_equal(result["cohorts"][-1]["attainable"] == [], True)
    data[0, 0] = np.nan
    with pytest.raises(ValueError, match="ten"):
        partial.partial(data, x)


def test_large_single_artifact_and_fixed_brightness():
    shift = np.full((4, 1), 2.0)
    spike = np.array([[100.0], [0.0], [0.0], [0.0]])
    single = outer.scores(spike, shift)
    coherent = outer.scores(shift, shift)
    np.testing.assert_equal(single["gaussian"] > coherent["gaussian"], [True])
    np.testing.assert_equal(single["student"] < coherent["student"], [True])
    np.testing.assert_allclose(coherent["gaussian"], 4.0)


def test_cache_binds_order_and_payload():
    payload = bytes(score_cache.SIZE)
    record = b'{"rows":[{"images":1,"reference_candidates":[1]}]}'
    expected = score_cache.bind(payload, record)
    with pytest.raises(ValueError, match="incomplete"):
        list(score_cache.samples(payload, record, expected))
    with pytest.raises(ValueError, match="changed"):
        list(score_cache.samples(payload, record + b" ", expected))
    with pytest.raises(ValueError, match="changed"):
        list(score_cache.samples(payload[:-1] + b"x", record, expected))
    with pytest.raises(ValueError, match="length"):
        score_cache.bind(payload[:-1], record)


def test_static_light_is_separate_from_temporal_scatter():
    cube = np.arange(15.0).reshape(3, 1, 5)
    scene = site_selection.conditions(cube)
    np.testing.assert_equal(scene["residual_mad_e_s"], 0.0)
    np.testing.assert_equal(scene["common_pixels"], 5)
    with pytest.raises(ValueError, match="incomplete"):
        site_selection.summarize({"plants": []}, cube)


def test_batch_matches_scalar_for_partial_nights_and_distinct_groups():
    x = np.repeat(np.arange(-80, 81, 10), 17)
    samples = []
    for n in [2, 1, 3, 2, 4]:
        top = np.sin(np.arange(n * len(x)).reshape(n, -1) ** 2)
        weight = np.ones_like(top)
        weight[0, : 3 if n != 3 else 100] = 0.0
        samples.append((np.stack([top, weight], 1), list(range(1, n + 1)), x))
    samples[-1][1][1] = 1
    batch = lr.batch_scores(samples)
    for i, sample in enumerate(samples):
        expected = lr.calibrate(*sample)
        if expected is None:
            np.testing.assert_equal(np.isnan(batch[:, i]).all(), True)
        else:
            np.testing.assert_allclose(batch[:, i], np.array(list(expected[1].values())), rtol=0, atol=1e-10)
    samples[0][0][0, 1, len(x) // 2] = 0
    with pytest.raises(ValueError, match="missing center"):
        lr.batch_scores(samples)


def test_sweep_keeps_each_layout_inside_allocation():
    with pytest.raises(ValueError, match="positive CPU"):
        score_sweep.layouts(0)
    for cap in (1, 2, 3, 4, 8, 13):
        cases = score_sweep.layouts(cap)
        np.testing.assert_equal({(1, 1), (cap, 1), (1, cap)}.issubset(cases), True)
        np.testing.assert_equal(len(set(cases)), len(cases))
        np.testing.assert_equal(all(1 <= w * t <= cap and min(w, t) == 1 for w, t in cases), True)
