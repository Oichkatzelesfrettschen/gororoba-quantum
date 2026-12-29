"""Card-free tests of the read between the members of the real sector 20 family."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_cross_gaps as cg  # noqa: E402


def equal(found: object, wanted: object) -> None:
    if found != wanted:
        pytest.fail(f"{found!r} is not {wanted!r}")


def straight() -> dict[str, Any]:
    """One member that crosses a pixel in each of 5 bins."""
    steps = np.arange(5.0)
    return {"times": steps, "pixels": np.stack([10 + steps, np.full(5, 7.0)], -1)[None]}


def test_the_gap_is_that_of_the_worst_bin() -> None:
    data = straight()
    track = data["pixels"][0].copy()
    track[3] += (0.3, 0.4)
    np.testing.assert_allclose(cg.gaps(data["pixels"], track), [0.5])


def test_the_response_takes_up_a_steady_offset_of_one_pixel_and_no_more() -> None:
    data = straight()
    bodies = np.stack([data["pixels"][0] + np.array([d, 0.0]) for d in (0.0, 1.0, 1.5, 2.0)])
    np.testing.assert_allclose(cg.responses(data, bodies), np.exp(-np.array([0, 0, 0.25, 1.0]) / 2.56))


def test_the_thinned_read_leaves_out_the_members_within_the_gap(tmp_path: Path, monkeypatch: Any) -> None:
    family = np.zeros((30, 4, 2)) + 0.1 * np.arange(30)[:, None, None] * np.array([1.0, 0.0])
    data = {"cube": None, "times": np.arange(4.0), "pixels": family}
    monkeypatch.setattr(cg, "load", lambda _: data)
    monkeypatch.setattr(cg, "read", lambda held, *_: (len(held["pixels"]), 0.5))
    cg.thinned_cmd(Path("case"), tmp_path, 0.5)
    rows = [r.split("\t") for r in (tmp_path / "case-thinned-0.5.tsv").read_text().splitlines()[1:]]
    equal(len(rows), 16 * len(cg.GAPS))
    for row in rows:
        far = np.abs(0.1 * np.arange(30) - 0.1 * int(row[0]))
        equal(int(row[4]), int((far >= float(row[3]) - 1e-12).sum()))
        equal(float(row[7]), float(row[4]))


def test_the_retained_summary_follows_from_its_tables_and_a_missing_value_is_refused(tmp_path: Path) -> None:
    held = ROOT / "docs/evidence/tess-tglc-star-model/blind-s19-cam3-ccd2/family-gaps"
    equal(cg.report(held), (held / "summary.txt").read_text())
    for path in held.glob("*.tsv"):
        (tmp_path / path.name).write_text(path.read_text())
    broken = tmp_path / "envelope-bodies-0.5.tsv"
    lines = broken.read_text().splitlines()
    broken.write_text("\n".join([lines[0], lines[1].rsplit("\t", 1)[0] + "\tnan", *lines[2:]]) + "\n")
    with pytest.raises(ValueError, match="does not hold"):
        cg.report(tmp_path)
