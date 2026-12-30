"""Tests of the reading of the sector 45 search: its verdicts, the balance of the orbits and the bright-star test."""

from __future__ import annotations

import gzip
import importlib.util
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

SOURCE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/second_sector_search_read.py"


def load() -> Any:
    spec = importlib.util.spec_from_file_location("second_sector_search_read", SOURCE)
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
    monkeypatch.setattr(READ, "verdicts", lambda _: [""])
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


def test_the_balance_is_zero_for_a_steady_source_and_grows_with_one_orbit(tmp_path: Path) -> None:
    head = "statistic\tvalue\tother\torbit1\torbit2\tshare1"
    rows = ["snr\t7\t14\t6\t8\t0.36", "snr\t5\t10\t10\t0\t0.5", "plain\t9\t9\t9\t0\t0.5"]
    (tmp_path / "peaks.gz").write_bytes(gzip.compress(("\n".join([head, *rows]) + "\n").encode()))
    got = [b for b, _ in READ.balance(tmp_path / "peaks.gz")]
    if not np.allclose(got, [0.0, 5 / np.sqrt(2)]):
        raise AssertionError(got)


def pair(ccd: str, passes: tuple[str, str], bodies: tuple[str, str]) -> dict[str, str]:
    return {"sector19": ccd, "pass19": passes[0], "pass45": passes[1], "body19": bodies[0], "body45": bodies[1]}


def test_links_count_bodies_of_their_ccd_chance_and_leads_apart() -> None:
    vs2, xv50 = "84922 (2003 VS2)", "470443 (2007 XV50)"
    forward = ("forward", "forward")
    linked = [
        pair("ccd4", forward, (vs2, vs2)),
        pair("ccd4", forward, (xv50, xv50)),  # the record names CCD 3 for this body
        pair("ccd3", forward, (xv50, "-")),
        pair("ccd4", forward, ("-", "-")),
        pair("ccd4", ("forward", "reverse"), ("-", "-")),
    ]
    links = [
        {"pass19": "reverse", "pass45": "reverse", "published": "7"},
        {"pass19": "reverse", "pass45": "forward", "published": "4"},
        {"pass19": "reverse", "pass45": "reverse", "published": "1"},
    ]
    if READ.link_counts(links, linked) != ([vs2], 8, 1):
        raise AssertionError(READ.link_counts(links, linked))


def test_a_crossing_that_was_never_tried_is_refused() -> None:
    links = [
        {"sector19": c, "pass19": a, "pass45": b, "pairs": "62500"}
        for c in ("ccd3", "ccd4")
        for a in ("forward", "reverse")
        for b in ("forward", "reverse")
    ]
    READ.complete(links)
    short = [{**links[0], "pairs": "62499"}, *links[1:]]
    for table in ([], links[:-1], [*links, links[0]], short):
        with pytest.raises(SystemExit):
            READ.complete(table)
