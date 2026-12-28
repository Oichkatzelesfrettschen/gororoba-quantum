"""The stored maps equal fresh ones and go stale with their inputs; the compiled orbit score equals its NumPy form."""

import numpy as np
import pytest

from tess import orbit_score, reuse


def require(condition):
    if not condition:
        raise AssertionError


def work(task):
    """Two maps from a file's number, or None for a negative one; it leaves a mark for each call."""
    path, factor = task
    with (path.parent / "calls").open("a") as f:
        f.write("x")
    value = float(path.read_text())
    if value < 0:
        return None
    top = np.arange(12, dtype=np.float32).reshape(3, 4) * value * factor
    return top, top + 1, float((top + 1).mean())


def files(task):
    return [task[0]]


@pytest.fixture
def place(tmp_path, monkeypatch):
    monkeypatch.setenv("GOROROBA_MAP_STORE", str(tmp_path / "store"))
    monkeypatch.setenv("GOROROBA_WORKERS", "1")
    (tmp_path / "a").write_text("2")
    (tmp_path / "b").write_text("-1")
    return tmp_path


def calls(folder):
    return len((folder / "calls").read_text())


def test_a_second_reading_computes_nothing_and_returns_the_same(place):
    tasks = [(place / "a", 1.0), (place / "b", 1.0)]
    first, second = (reuse.maps(work, tasks, files) for _ in range(2))
    fresh = work(tasks[0])
    require(calls(place) == 3)
    require(first[1] is None and second[1] is None)
    for got in (first[0], second[0]):
        require(all(np.array_equal(a, b) and a.dtype == b.dtype for a, b in zip(got[:2], fresh[:2], strict=True)))
        require(got[2] == fresh[2])


def test_a_changed_file_or_parameter_is_computed_anew(place):
    reuse.maps(work, [(place / "a", 1.0)], files)
    (place / "a").write_text("35")
    require(reuse.maps(work, [(place / "a", 1.0)], files)[0][0][0, 1] == 35)
    require(reuse.maps(work, [(place / "a", 2.0)], files)[0][0][0, 1] == 70)
    require(calls(place) == 3)


def test_without_a_store_nothing_is_written(place, monkeypatch):
    monkeypatch.delenv("GOROROBA_MAP_STORE")
    reuse.maps(work, [(place / "a", 1.0)], files)
    require(not (place / "store").exists())


def test_compiled_scores_equal_the_numpy_form():
    angle = np.arange(30 * 21 * 21).reshape(30, 21, 21)
    top, weight = np.sin(angle * 0.7) + 0.4, 2 + np.cos(angle * 0.3)
    change = np.cos(np.arange(30 * 2 * 6).reshape(30, 2, 6))
    trials = np.sin(np.arange(40 * 6).reshape(40, 6)) * np.linspace(0, 4, 40)[:, None]
    refused = np.array([(np.abs(change @ q) >= 4.5).any() for q in trials])
    require(0 < refused.sum() < 40)
    slow = orbit_score.reference(change, top, weight, trials, 0.5)
    require(np.array_equal(slow == orbit_score.REFUSED, refused))
    for threads in (1, 2):
        require(np.allclose(orbit_score.score(change, top, weight, trials, 0.5, threads), slow, rtol=1e-10, atol=1e-12))
    a, b = orbit_score.each_image(change, top, weight, trials[3], 0.5)
    require(-(max(a.sum(), 0) ** 2) / b.sum() / 2 == pytest.approx(slow[3], rel=1e-10))
