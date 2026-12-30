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
    member = straight()["pixels"][0]
    near, far = member.copy(), member.copy()
    near[[1, 3]] += [(0.1, 0.0), (0.3, 0.4)]
    far += (1.2, 0.0)
    np.testing.assert_allclose(cg.gaps(np.stack([near, far]), member), [0.5, 1.2])
    # a step of one pixel brings the second within 0.2 px, and leaves the first where it is
    np.testing.assert_allclose(cg.shifted_gaps(np.stack([near, far]), member), [0.5, 0.2])


def test_members_that_share_their_shifts_keep_their_own_midpoints() -> None:
    data = straight()
    track = data["pixels"][0]
    pixels = np.stack([track, track + (4.0, 0.0), track + (4.0, 0.0)])
    np.testing.assert_allclose(cg.member_paths(data, pixels), pixels)
    np.testing.assert_allclose(cg.responses(data, pixels[1:2] + (0.5, 0.0), pixels), [np.exp(-0.25 / 2.56)])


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
        np.testing.assert_allclose(float(row[5]), far[far >= float(row[3]) - 1e-12].min(), atol=1e-9)


def test_the_shifted_read_leaves_out_every_pixel_step_and_the_tail_takes_the_loose_orbits(
    tmp_path: Path, monkeypatch: Any
) -> None:
    # a line of members on a slant, so that steps on both axes bring one nearer
    slant = np.array([0.0313, 0.0217])
    family = np.zeros((299, 4, 2)) + np.arange(299)[:, None, None] * slant
    data = {"cube": np.zeros(1), "times": np.arange(4.0), "pixels": family}
    monkeypatch.setattr(cg, "load", lambda _: data)
    monkeypatch.setattr(cg.cross, "gaussian_inject", lambda *_: np.ones(1))

    class Counted:
        def __init__(self, _: Any, cube: np.ndarray) -> None:
            self.base = 100 * float(cube[0])

        def read(self, keep: np.ndarray, _: Any) -> tuple[float, float]:
            return self.base + keep.sum(), 0.5

    monkeypatch.setattr(cg, "score_maps", Counted)
    cg.shifted_cmd(Path("case"), tmp_path, 0.5)
    rows = [[float(c) for c in r.split("\t")] for r in (tmp_path / "case-shifted-0.5.tsv").read_text().splitlines()[1:]]
    equal(len({r[0] for r in rows}), 16)
    for r in rows:
        off = (np.arange(299) - r[0])[:, None] * slant
        away = np.min([np.hypot(*(off + (x, y)).T) for x in (-1, 0, 1) for y in (-1, 0, 1)], axis=0)
        left = int((away >= r[3]).sum())
        equal([r[4], r[7], r[9]], [left, 100 + left, left])

    drawn = np.stack([family[0] - (0.0, d) for d in (0.1, 0.5, 0.9)])
    monkeypatch.setattr(cg, "envelope", lambda *_: (data, drawn))
    monkeypatch.setattr(cg, "read", lambda _, body, *__: (-body[0, 1], 0.5))
    for tail, wanted in ((True, [0.5, 0.9]), (False, [0.1, 0.5, 0.9])):
        cg.bodies_cmd(Path(), Path(), tmp_path, 0.5, 0, tail)
        lines = (tmp_path / f"envelope-{'tail' if tail else 'bodies'}-0.5.tsv").read_text().splitlines()[1:]
        equal([float(t.split("\t")[4]) for t in lines], wanted)


def test_one_set_of_maps_reads_any_part_of_the_family(monkeypatch: Any) -> None:
    size = (60, 60)
    maps = [(np.full(size, 1.0), [0]), (np.full(size, 3.0), [1, 2])]
    maps[1][0][30, 31] = 9.0
    centers = np.array([[30, 30], [30, 30], [31, 30]])
    monkeypatch.setattr(cg.cross, "trial_scores", lambda *_: (maps, None, [m for _, m in maps], centers, size))
    monkeypatch.setattr(cg.cross, "forced_map", lambda z: z)
    monkeypatch.setattr(cg.cross, "bundle_exclusion", lambda *_: 5)
    held = cg.score_maps({}, np.zeros(1))
    scores = [held.read(np.array(keep, dtype=bool), (0, 0))[0] for keep in ((1, 1, 1), (1, 1, 0), (1, 0, 0))]
    equal(scores, [9.0, 3.0, 1.0])


@pytest.mark.audit
def test_the_retained_summary_follows_from_its_tables() -> None:
    held = ROOT / "docs/evidence/tess-tglc-star-model/blind-s19-cam3-ccd2/family-gaps"
    equal(cg.report(held), (held / "summary.txt").read_text())


def test_a_table_with_a_missing_value_is_refused(tmp_path: Path) -> None:
    held = ROOT / "docs/evidence/tess-tglc-star-model/blind-s19-cam3-ccd2/family-gaps"
    for path in held.glob("*.tsv"):
        (tmp_path / path.name).write_text(path.read_text())
    broken = tmp_path / "envelope-bodies-0.5.tsv"
    lines = broken.read_text().splitlines()
    broken.write_text("\n".join([lines[0], lines[1].rsplit("\t", 1)[0] + "\tnan", *lines[2:]]) + "\n")
    with pytest.raises(ValueError, match="does not hold"):
        cg.report(tmp_path)


def test_the_report_gives_gains_and_the_spread_over_places(tmp_path: Path) -> None:
    held = ROOT / "docs/evidence/tess-tglc-star-model/blind-s19-cam3-ccd2/family-gaps"
    for path in held.glob("*.tsv"):
        (tmp_path / path.name).write_text(path.read_text())
    places = cg.cross.INJECT_PLACES
    base = "".join(f"{x}\t{y}\t1.0\n" for x, y in places)
    (tmp_path / "envelope-places.tsv").write_text("dx\tdy\tscore\n" + base)
    # a body between members gains 1 where one on a member gains 2, and the first 4 of 16 places find it
    row = "{}\t{}\t0\t0.200\t2.0\t{}\t3.0\t0.001\n"
    rows = "".join(row.format(*places[k % 16], 0.001 if k % 16 < 4 else 0.5) for k in range(48))
    head = "dx\tdy\tmember\tgap_px\tscore_between\tp_between\tscore_member\tp_member\n"
    (tmp_path / "envelope-bodies-0.5.tsv").write_text(head + rows)
    line, places_line = [t for t in cg.report(tmp_path).splitlines() if t.startswith("bodies-0.5:")]
    wanted = "summed gain between over on members 0.500, found 12 and 48 of 48, rate over places 0.25"
    equal(wanted in line and line.endswith("a standard error of 0.11"), True)
    # those four are (16, 0), (-16, 0), (0, 16) and (0, -16): one place above the family's own and one below
    equal("agree 12, places that recover all 4 of 16, none (16, 16)" in places_line, True)
    equal(places_line.endswith("rows above the family's place 3 of 21, below 3 of 21"), True)
