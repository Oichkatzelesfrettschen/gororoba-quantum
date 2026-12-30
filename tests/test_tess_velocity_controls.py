"""Blind rate coverage, paired mask contrasts and whole-field background diagnostics."""

import os
import sys
from collections import Counter
from pathlib import Path
from unittest import TestCase

import numpy as np
import pytest

os.environ.setdefault("TRITON_DEFAULT_FP_FUSION", "0")
MODEL = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"
BOX = MODEL / "background-box-size"
sys.path[:0] = [str(MODEL), str(BOX)]

import blind_search_ccd as b  # noqa: E402
import velocity_controls as controls  # noqa: E402
import velocity_geometry as geometry  # noqa: E402
import velocity_mask as mask  # noqa: E402
import velocity_recovery as recovery  # noqa: E402
import velocity_search as search  # noqa: E402

check = TestCase()


def test_motion():
    direction = np.array([0.6, 0.8, 0])
    expected = np.array([-0.8, 0.6, 0]) * np.pi / 180 / 3600
    for rate in (*search.RATES, 0):
        v = b.east_velocity(direction, 45, rate)
        np.testing.assert_allclose(v, 45 * rate * expected, atol=1e-17)
        check.assertLess(abs(direction @ v), 1e-17)
    with pytest.raises(ValueError, match="require grid7"):
        b.prepare_core(None, None, "forward", 0, 0, grid7_rates={})


def test_balanced_schedule():
    old = b.CAMERA, b.CCD, b.GRID7_FACTORS
    with search.field_settings("32"):
        check.assertEqual((b.CAMERA, b.CCD), (3, 2))
        rates = search.schedule()
        sites = b.grid7_injections(45, 1)
        check.assertEqual(set(Counter(((f, d, rates[x, y]) for x, y, f, d in sites)).values()), {4})
        for c in range(64):
            chosen = [rates[x, y] for x, y, *_ in sites[4 * c : 4 * c + 4]]
            check.assertEqual(sorted(chosen), list(search.RATES))
            check.assertEqual(chosen, [search.RATES[(c // 16 + m) % 4] for m in range(4)])
    check.assertEqual((b.CAMERA, b.CCD, b.GRID7_FACTORS), old)


def test_path():
    check.assertEqual(recovery.detection(7, 7, 1, 1), (0, 0))
    check.assertEqual(recovery.detection(np.nan, 7, 0, 0), (0, 0))
    check.assertEqual(recovery.detection(8, 7, 0, 0), (1, 0))
    check.assertEqual(recovery.detection(8, 7, 2, 1), (1, 0))
    check.assertEqual(recovery.detection(8, 7, 2, 2), (1, 1))
    with pytest.raises(ValueError):
        recovery.detection(8, 7, 1, 2)
    rows = [{"column": x, "row": 0} for x in (3, 2, 0)]
    check.assertIs(recovery.nearest(rows, 0, 0), rows[1])
    check.assertIs(recovery.nearest(rows, 0, 3), None)


def test_missing_shell_and_core(tmp_path, monkeypatch):
    monkeypatch.setattr(recovery, "REFERENCE", tmp_path)
    (tmp_path / "c14-thresholds-b5.tsv").write_text("shell\tR_s\n1\t8\nall\t8\n")
    with pytest.raises(ValueError, match="incomplete"):
        recovery.cut("14")
    with pytest.raises(SystemExit, match="64 cores"):
        recovery.peaks(tmp_path, "grid7")
    monkeypatch.setattr(b, "_peaks", lambda *args, **kw: ("", [{"core": "0,0", "statistic": "snr", "rank": "1"}]))
    with pytest.raises(ValueError, match="ranks"):
        recovery.peaks(tmp_path, "grid7")


def draws():
    labels = ["data", "white", *(f"phase{i:02}" for i in range(1, 20))]
    return [
        dict(
            kind=name,
            phase=None if i < 2 else f"{i:064x}",
            coverage=[16] * 4,
            finite=100,
            maxima=[i] * 4,
            core_max=np.full((4, 8, 8), i).tolist(),
        )
        for i, name in enumerate(labels)
    ]


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("kind", "phase01"),
        ("phase", f"{2:064x}"),
        ("phase", "z" * 64),
        ("coverage", [15] * 4),
        ("finite", np.inf),
        ("maxima", [99] * 4),
        ("core_max", np.zeros((4, 8, 7)).tolist()),
    ],
)
def test_control_rejections(key, value):
    rows = draws()
    check.assertEqual(controls.reduce_draws(rows).shape, (21, 64))
    rows[-1][key] = value
    with pytest.raises(ValueError):
        controls.reduce_draws(rows)


@pytest.mark.audit
def test_spatial_comparison(capsys):
    tied = controls.spatial_ranks(np.ones((20, 64)))
    check.assertTrue(tied["outside"] == 0 and tied["field_rank"] == tied["outside_rank"] == 20)
    controls.summarize(BOX / "velocity/maxima.tsv")
    lines = capsys.readouterr().out.splitlines()
    check.assertEqual(len(lines), 3)
    for line, rank, count, local in zip(lines, (2, 7, 1), (12, 10, 13), (1, 2, 1), strict=True):
        check.assertIn(f"'field_rank': {rank},", line)
        check.assertIn(f"'outside': {count},", line)
        check.assertIn(f"'outside_rank': {local}}}", line)


@pytest.mark.audit
def test_paired_mask():
    root = MODEL / "blind-s19-cam3-ccd2/cross-sector"
    groups = list(mask.paired(root))
    check.assertEqual(len(groups), 16)
    check.assertIn(("0.26", "mask_ring", 5, 4, 2, 3), groups)
    check.assertIn(("0.26", "mask_clear", 5, 7, 4, 2), groups)
    check.assertTrue(all((right - left == gained - lost for _, _, left, right, gained, lost in groups)))
    folder = root / "20-3-4-masked"
    with pytest.raises(ValueError, match="unpaired"):
        mask.outcomes(folder / "injections1-0.26.tsv", mask.read(folder / "clear-places.tsv"), True)


def test_shared_midpoint():
    shifts = np.zeros((1, 3, 2))
    live = np.ones(3, bool)
    aim = np.zeros((3, 2))
    aim[1, 0] = 5
    check.assertEqual(geometry.possible(shifts, live, aim), (True, False))
    aim[:, 0] = [-4, 0, 4]
    check.assertEqual(geometry.possible(shifts, live, aim), (False, False))
    aim[:, 0] = [4, 3, 0]
    check.assertEqual(geometry.possible(shifts, live, aim), (True, True))
    check.assertEqual(geometry.possible(shifts, ~live, aim), (False, False))


def test_parallax_sign():
    row = {"observer_east_au_day": "0.01", "distance": "45", "selected_distance": "50", "rate": "18"}
    check.assertTrue(recovery.compensates(row))
    check.assertTrue(recovery.outside_disk(row))
    row["rate"] = "-6"
    check.assertFalse(recovery.compensates(row))
    check.assertFalse(recovery.outside_disk(row))


@pytest.mark.audit
def test_reversed_geometry():
    base = recovery.boxes.read(BOX / "velocity/geometry.tsv")
    swapped = recovery.boxes.read(BOX / "velocity/swapped.tsv")
    check.assertEqual(len(base), 512)
    touched = Counter()
    for field in ("14", "32"):
        with search.field_settings(field):
            sites = b.grid7_injections(45, 1)
            rates = search.schedule()
        for site, row, other in zip(
            sites, (r for r in base if r["ccd"] == field), (r for r in swapped if r["ccd"] == field), strict=True
        ):
            x, y, _, d = site
            for source, sign in ((row, 1), (other, -1)):
                rate = int(source["rate"])
                check.assertEqual((int(source["x"]), int(source["y"]), rate), (x, y, sign * rates[x, y]))
                check.assertGreater(int(source["n"]), 0)
                check.assertLessEqual(
                    int(source["shell_path"]), min(int(source["any_path"]), int(source["shell_ends"]))
                )
                if d == 80 and abs(rate) == 18:
                    check.assertEqual(source["shell_path"], "0")
                    touched[rate, int(source["any_path"])] += 1
    check.assertEqual(touched, Counter({(18, 0): 64, (-18, 1): 60, (-18, 0): 4}))


@pytest.mark.audit
def test_retained_velocity():
    rows = recovery.boxes.read(BOX / "velocity/sites.tsv")
    paths = recovery.boxes.read(BOX / "velocity/geometry.tsv")
    check.assertEqual(
        list(recovery.geometry_counts(rows, paths)),
        [("14", 240, 224, 226, 73, 34, 5, 5), ("32", 234, 218, 226, 226, 58, 15, 14)],
    )
    for field, expected in (("14", [18, 22, 20, 13]), ("32", [60, 62, 62, 42])):
        block = [r for r in rows if r["ccd"] == field]
        check.assertEqual(
            [sum(int(r["strict"]) for r in block if int(r["rate"]) == rate) for rate in search.RATES], expected
        )
    outside = [r for r in rows if int(r["strict"]) and recovery.outside_disk(r)]
    check.assertEqual(len(outside), 94)
    check.assertTrue(all(recovery.compensates(r) for r in outside))
    with pytest.raises(ValueError, match="site"):
        recovery.validate([rows[1], *rows[1:]])
    with pytest.raises(ValueError, match="changed recovery"):
        recovery.validate([{**rows[0], "hit": "1"}, *rows[1:]])
    with pytest.raises(ValueError, match="unpaired"):
        list(recovery.geometry_counts(rows, paths[::-1]))


@pytest.mark.audit
def test_summary_labels(capsys):
    recovery.summarize(recovery.boxes.read(BOX / "velocity/sites.tsv"))
    header, *lines = capsys.readouterr().out.splitlines()
    reports = [dict(zip(header.split(), line.split(), strict=True)) for line in lines]
    check.assertEqual(len(reports), 8)
    (chosen,) = [r for r in reports if r["ccd"] == "32" and r["rate"] == "18"]
    check.assertEqual((chosen["wrong_strict"], chosen["wrong_midpoint"]), ("18", "19"))
    check.assertEqual(sum(int(r["wrong_strict"]) for r in reports), 92)
    check.assertEqual(sum(int(r["wrong_midpoint"]) for r in reports), 93)


def test_reconstruction_dispatch(monkeypatch, tmp_path):
    """Simulate fresh worker settings, including the detector switch, on an empty listing."""
    old = b.CAMERA, b.CCD, b.GRID7_FACTORS
    field = "32"
    with search.field_settings(field):
        sites = b.grid7_injections(45, 1)
        rates = search.schedule()
    binned = tmp_path / "binned"
    binned.mkdir()
    np.save(binned / "time.npy", np.arange(10.0))
    (binned / "wcs.txt").write_text("synthetic")
    monkeypatch.setattr(b, "check_field", lambda path: None)
    monkeypatch.setattr(b.s19, "tess_positions", lambda src, sector, t: np.zeros((len(t), 3)))
    monkeypatch.setattr(recovery, "cut", lambda f: 7.0)

    def lists(folder, mode):
        group = [{"value": "7.0"}] if mode == "reverse" else []
        return {f"{i},{j}": group for i in range(8) for j in range(8)}

    monkeypatch.setattr(recovery, "peaks", lists)
    refs = [
        dict(
            ccd=field,
            x=x,
            y=y,
            factor=f,
            distance=d,
            score="nan",
            hit=0,
            blank=0,
            true_shell=0,
            n=0,
            worst="nan",
            within2=0,
            selected_distance="nan",
        )
        for x, y, f, d in sites
    ]
    monkeypatch.setattr(recovery.boxes, "read", lambda path: refs)

    class Frame:
        def slice(self, region):
            check.assertEqual((b.CAMERA, b.CCD, b.GRID7_FACTORS), (3, 2, search.boxes.FAINT))
            return self

        def all_pix2world(self, pixel, origin):
            return [(0.0, 0.0)]

    monkeypatch.setattr(recovery, "_frame", lambda header: Frame())

    def dispatch(worker, pairs, min_items):
        check.assertEqual(len(pairs), 256)
        check.assertLessEqual(min_items, len(pairs))
        with search.field_settings("14"):
            result = [worker(pair) for pair in pairs[:2]]
            check.assertEqual((b.CAMERA, b.CCD), (1, 4))
            return result

    monkeypatch.setattr(recovery.parallel, "ordered_map", dispatch)
    result = recovery.extract(field, tmp_path, tmp_path)
    check.assertEqual([row[:6] for row in result], [[field, *site, rates[site[:2]]] for site in sites[:2]])
    check.assertEqual((b.CAMERA, b.CCD, b.GRID7_FACTORS), old)


def test_reverse_blank_veto(monkeypatch):
    rows = {i: dict(dx="0", dy="0", p="1", p_reverse="1", recovered="0") for i in range(16)}
    monkeypatch.setattr(mask, "read", lambda path: rows)
    path = Path("injections1-0.tsv")
    for key in ("p", "p_reverse"):
        for i in range(3):
            rows[i][key] = "0.01"
            rows[i]["recovered"] = str(int(key == "p"))
            if i < 2:
                mask.outcomes(path, rows, True, blank=True)
        with pytest.raises(ValueError, match="blank"):
            mask.outcomes(path, rows, True, blank=True)
        for row in rows.values():
            row.update(p="1", p_reverse="1", recovered="0")
    rows[0]["p_reverse"] = "nan"
    with pytest.raises(ValueError, match="rank"):
        mask.outcomes(path, rows, True, blank=True)
