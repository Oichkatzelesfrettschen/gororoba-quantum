"""Guard support intersections, signed flux, stellar color terms and paired season holdouts."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/survey-response"))
import held_seasons as h  # noqa: E402
import refraction as d  # noqa: E402
import star_transfer as s  # noqa: E402


def test_maximum_excludes_incomplete_tracks_and_counts_ties():
    x = np.zeros((2, len(h.X)))
    x[0, h.CENTER] = 5
    x[1, :3] = [6, 5, 10]
    x[0, 2] = np.nan
    r = h.maximum([(x[0], [1.0, -1.0], 1, 2), (x[1], [], 2, 1)])
    if r["rank"] != 3 / 288 or r["positive_split"] or not r["tail_resolved"]:
        raise AssertionError(r)
    x[1, h.CENTER] = np.nan
    with pytest.raises(ValueError, match="target"):
        h.maximum([(x[1], [], 2, 1)])


def test_missing_support_and_negative_flux():
    scores = h.score(np.array([[[-1.0, 1.0], [1.0, 0.0]]]))
    np.testing.assert_equal(scores, [-1.0, np.nan])


def test_color_transfer():
    c = np.linspace(0.2, 1.4, 25)
    g = dict(band="g", magnitude=22.7, **s.fit(c, 0.02 - 0.1 * c))
    r = dict(band="r", magnitude=22.0, **s.fit(c, 0.1 * c))
    np.testing.assert_allclose(s.transfer(g, r)["g_minus_r"], 0.6)
    with pytest.raises(ValueError, match="insufficient"):
        s.fit(np.ones(25), c)


def test_zenith_prediction_uses_other_seasons():
    rows = []
    for y in range(4):
        for sign in [-1, 1]:
            for band in ("zg", "zr"):
                rows.append([y, sign, band, 1, 0, 1, sign, 0, [sign if band == "zg" else 0, 0]])
    out = d.compare(rows)["totals"]
    if out["zenith"] != 0 or out["fixed"] <= 0:
        raise AssertionError(out)
    with pytest.raises(ValueError, match="three"):
        d.compare(rows[:5])


def test_verify_rejects_unlisted_and_changed_files(tmp_path, monkeypatch):
    monkeypatch.setattr(h.z, "names", lambda row: ("base/", ["data"]))
    monkeypatch.setattr(h, "manifest", lambda: {})
    with pytest.raises(ValueError, match="unlisted"):
        h.verify(tmp_path, {})
    (tmp_path / "data").write_bytes(b"changed")
    monkeypatch.setattr(h, "manifest", lambda: {"base/data": "0" * 64})
    with pytest.raises(ValueError, match="identity"):
        h.verify(tmp_path, {})


def test_completed_rank_is_bounded_even_for_a_tied_incomplete_track():
    values = np.zeros((2, len(h.X)))
    values[0, h.CENTER] = 6
    values[1, 0] = 6
    values[0, :2] = np.nan
    result = h.rank_bounds(values)
    np.testing.assert_equal(result["known_ge"], 1)
    np.testing.assert_equal(result["unresolved"], 1)
    for replacement, key in [(-5, "best_possible"), (8, "worst_possible")]:
        filled = np.nan_to_num(values, nan=replacement)
        measured = h.maximum([(v, [], i, 1) for i, v in enumerate(filled)])
        np.testing.assert_equal(measured["rank"], result[key])
    with pytest.raises(ValueError, match="incomplete"):
        h.scaled_maximum([(values[0], [], 0, 1)])


def test_night_scale_changes_the_winning_night_without_changing_the_lattice():
    noisy = np.where(np.arange(len(h.X)) % 2, 4.0, -4.0)
    quiet = np.zeros_like(noisy)
    noisy[h.CENTER], quiet[h.CENTER] = 8, 5
    nights = [(noisy, [], 1, 1), (quiet, [], 2, 1)]
    np.testing.assert_equal(h.maximum(nights)["btjd"], 1)
    adjusted = h.scaled_maximum(nights)
    np.testing.assert_equal(adjusted["btjd"], 2)
    np.testing.assert_equal(adjusted["controls"], 288)
