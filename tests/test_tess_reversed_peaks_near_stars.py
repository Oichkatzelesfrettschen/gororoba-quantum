"""Tests of the test that asks whether high reversed peaks lie near bright stars."""

from __future__ import annotations

import gzip
import importlib.util
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

SOURCE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/reversed_peaks_near_stars.py"


def load() -> Any:
    spec = importlib.util.spec_from_file_location("reversed_peaks_near_stars", SOURCE)
    if spec is None or spec.loader is None:
        raise AssertionError(SOURCE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


READ = load()


def table(path: Path, rows: list[tuple[str, str, float, float, float]]) -> None:
    lines = ["core\tstatistic\tvalue\tcolumn\trow"] + ["\t".join(map(str, r)) for r in rows]
    path.write_bytes(gzip.compress(("\n".join(lines) + "\n").encode()))


def test_the_highest_peak_of_each_core_counts_by_the_normalized_score(tmp_path: Path) -> None:
    table(
        tmp_path / "peaks.gz",
        [("0,0", "snr", 5.0, 1, 2), ("0,0", "snr", 6.0, 3, 4), ("0,0", "plain", 9.0, 5, 6), ("0,1", "snr", 7.0, 7, 8)],
    )
    if READ.highest(tmp_path / "peaks.gz") != [(7.0, 7.0, 8.0, "0,1"), (6.0, 3.0, 4.0, "0,0")]:
        raise AssertionError(READ.highest(tmp_path / "peaks.gz"))


def verdict(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, offset: float) -> float:
    """The p value for 20 cores whose peaks lie offset px from a star of a sparse square lattice."""
    stars = [(100.0 + 80 * i, 100.0 + 80 * j) for i in range(25) for j in range(25)]
    text = "star\tcolumn\trow\tG\n" + "".join(f"s\t{c}\t{r}\t9\n" for c, r in stars)
    (tmp_path / "stars.tsv").write_text(text, encoding="utf-8")
    table(tmp_path / "peaks.gz", [(f"{k},0", "snr", 6 + k / 100, stars[k][0] + offset, stars[k][1]) for k in range(20)])
    monkeypatch.setattr(READ, "STARS", tmp_path / "stars.tsv")
    monkeypatch.setattr(READ, "PEAKS", tmp_path / "peaks.gz")
    line = next(t for t in READ.report_text().splitlines() if t.startswith("the 20 highest cores"))
    return float(line.rsplit(" ", 1)[1])


def test_peaks_on_stars_are_told_from_peaks_away_from_them(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    near, far = (verdict(tmp_path, monkeypatch, offset) for offset in (3.0, 38.0))
    if not (near < 1e-6 and far > 0.5):
        raise AssertionError((near, far))


def test_distances_are_to_the_nearest_star() -> None:
    got = READ.nearest(np.array([[0.0, 0.0], [10.0, 0.0]]), np.array([[4.0, 3.0], [10.0, 2.0]]))
    if not np.allclose(got, [5.0, 2.0]):
        raise AssertionError(got)
