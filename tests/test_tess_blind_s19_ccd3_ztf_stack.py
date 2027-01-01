"""Synthetic-image tests of the ZTF stack along a TESS peak's track: matched filter, scan, withheld cell and orbits."""

from __future__ import annotations

import argparse
import importlib.util
import io
import math
import sys
from pathlib import Path

import numpy as np
import pytest
from astropy.io import fits
from astropy.wcs import WCS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_ccd3_ztf_identity as identity  # noqa: E402
import blind_s19_ccd3_ztf_stack as z  # noqa: E402

ROW = {
    "filefracday": "20191202281319",
    "field": "702",
    "ccdid": "7",
    "qid": "2",
    "filtercode": "zr",
    "imgtypecode": "o",
}
N0 = z.unit(69.96, 39.66)
CORNER = (N0, *z.basis(N0))
NOISE = 5.0
ZERO = 26.0


def require(holds):
    if not holds:
        raise AssertionError


def write_frame(store, seed=39594, shape=(700, 700)):
    """A noise image of 1.01 arcsec pixels about N0 with a Gaussian PSF of 2 arcsec width; returns the PSF."""
    wcs = WCS(naxis=2)
    wcs.wcs.crpix, wcs.wcs.crval = [351.0, 351.0], [69.96, 39.66]
    wcs.wcs.cd = np.array([[-2.8e-4, 7e-6], [-7e-6, -2.8e-4]])
    wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    header = wcs.to_header()
    header["MAGZP"] = ZERO
    data = np.random.default_rng(seed).normal(0.0, NOISE, shape).astype(np.float32)
    _, (image, psf_name) = z.names(ROW)
    fits.HDUList([fits.PrimaryHDU(), fits.ImageHDU(data, header)]).writeto(store / image)
    y, x = np.mgrid[-12:13, -12:13]
    psf = np.exp(-(x**2 + y**2) / (2 * 0.85**2))
    fits.PrimaryHDU((psf / psf.sum()).astype(np.float32)).writeto(store / psf_name)
    return psf / psf.sum()


def maps_with(tmp_path, half, bodies):
    with_body = z.frame_maps((tmp_path, ROW, np.zeros(2), half, CORNER, bodies))
    return with_body, z.frame_maps((tmp_path, ROW, np.zeros(2), half, CORNER, []))


def test_matched_filter_finds_a_source_at_its_place_and_strength(tmp_path):
    psf = write_frame(tmp_path)
    magnitude = 22.0
    (top, weight, _), (empty, same, _) = maps_with(tmp_path, 100, [((30.0, -20.0), magnitude)])
    s, quiet = (top - empty) / np.sqrt(weight), empty / np.sqrt(same)
    y, x = np.unravel_index(np.argmax(s), s.shape)
    require((x - 100, y - 100) == pytest.approx((30, -20), abs=1))
    expected = 10 ** (-0.4 * (magnitude - ZERO)) * math.sqrt((psf**2).sum()) / NOISE
    require(s.max() == pytest.approx(expected, rel=0.1))
    require(abs(quiet.mean()) < 0.1)
    require(quiet.std() == pytest.approx(1.0, abs=0.1))
    # a source of the reference magnitude 22.5 raises top by the weight, which makes the sum over images optimal
    require((top - empty)[80, 130] / weight[80, 130] == pytest.approx(10 ** (-0.4 * (magnitude - 22.5)), rel=0.1))


def test_bright_pixels_are_removed(tmp_path):
    write_frame(tmp_path)
    (top, weight, _), _ = maps_with(tmp_path, 60, [((0.0, 0.0), 14.0)])
    unclipped = 10 ** (-0.4 * (14.0 - ZERO)) * 0.33 / NOISE
    require(np.abs(top / np.sqrt(np.maximum(weight, weight.max() * 1e-3))).max() < 0.01 * unclipped)


def test_an_image_off_the_path_has_no_weight_there(tmp_path):
    write_frame(tmp_path)
    top, weight, mean = z.frame_maps((tmp_path, ROW, np.array([330.0, 0.0]), 60, CORNER, []))
    beyond = np.s_[:, -20:]
    near = np.s_[:, :40]
    require(mean > 0)
    require(not weight[beyond].any() and not top[beyond].any())
    require((weight[near] > 0).all())


def test_absent_file_gives_no_map(tmp_path):
    require(z.frame_maps((tmp_path, ROW, np.zeros(2), 60, CORNER, [])) is None)


NEEDS_TORCH = pytest.mark.skipif(importlib.util.find_spec("torch") is None, reason="needs torch")


@pytest.fixture
def on_processor(monkeypatch):
    """scan takes a card where it sees one; its arithmetic is the same on the processor, whose memory no other
    process holds."""
    import torch

    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    return torch


@NEEDS_TORCH
def test_scan_leaves_a_full_card_alone(monkeypatch, on_processor):
    def full(*args, **kwargs):
        raise on_processor.OutOfMemoryError("the card is full")

    monkeypatch.setattr(on_processor.cuda, "_lazy_init", full)
    monkeypatch.setattr(z, "HALF", 40)
    weight = np.ones((3, 101, 101), np.float32)
    best, _ = z.scan(weight, weight, z.T0 + np.arange(3.0), np.zeros((1, 3, 2)), np.array([0.0]))
    require(best == pytest.approx(math.sqrt(3)))


@NEEDS_TORCH
def test_scan_recovers_position_rate_and_weight(monkeypatch, on_processor):
    """Nights of one group span five days, both axes curve, and the weights differ by night and vanish over a stripe."""
    monkeypatch.setattr(z, "HALF", 40)
    times = z.T0 + np.array([-40.0, -37.5, -35.0, -20.0, 0.0, 2.5, 5.0, 21.0, 40.0])
    rates = np.arange(-22, 23) * z.RATE_STEP
    half = 40 + 90
    bend = 0.01 * (times - z.T0) ** 2
    offsets = np.stack([np.zeros((9, 2)), np.stack([bend, -bend], 1)])
    y, x = np.mgrid[-half : half + 1, -half : half + 1]
    depth = np.array([1.0, 0.3, 2.0, 1.0, 0.5, 1.5, 1.0, 0.7, 1.0])
    weight = np.broadcast_to(depth[:, None, None], (9, *x.shape)).astype(np.float32).copy()
    top = np.random.default_rng(45093).normal(0.0, 1.0, weight.shape).astype(np.float32) * np.sqrt(weight)
    for k, t in enumerate(times):
        px, py = np.array([10.0, -6.0]) + offsets[1, k] + np.array([1.0, -0.8]) * (t - z.T0)
        top[k] += 6.0 * depth[k] * np.exp(-((x - px) ** 2 + (y - py) ** 2) / (2 * 1.2**2)).astype(np.float32)
    weight[:, :, :40] = 0.0
    top[:, :, :40] = 0.0
    best, argument = z.scan(top, weight, times, offsets, rates)
    iy, ix = np.unravel_index(np.argmax(best), best.shape)
    code = int(argument[iy, ix])
    require((ix - 40, iy - 40) == pytest.approx((10, -6), abs=1))
    require(code // len(rates) ** 2 == 1)
    require(rates[code % len(rates)] == pytest.approx(1.0, abs=0.051))
    require(rates[code // len(rates) % len(rates)] == pytest.approx(-0.8, abs=0.051))
    require(best.max() == pytest.approx(6.0 * math.sqrt(depth.sum()), rel=0.15))


@NEEDS_TORCH
@pytest.mark.parametrize("axis", [0, 1])
def test_scan_sums_the_weight_where_the_track_goes(monkeypatch, on_processor, axis):
    """With a numerator of 1 everywhere S is the count of nights over the root of the weight summed along the track."""
    monkeypatch.setattr(z, "HALF", 40)
    times = z.T0 + np.array([4.0, 8.0, 20.0, 24.0, 40.0, 44.0])
    rates = np.array([0.96])
    half = 40 + 110
    offsets = np.zeros((1, 6, 2))
    offsets[0, :, axis] = [20.0, 20.0, 28.0, 28.0, 36.0, 36.0]
    ramp = np.exp(0.03 * np.arange(-half, half + 1.0))
    field = np.broadcast_to(ramp[None, :] if axis == 0 else ramp[:, None], (2 * half + 1, 2 * half + 1))
    weight = np.repeat(field[None], 6, 0).astype(np.float32)
    best, _ = z.scan(np.ones_like(weight), weight, times, offsets, rates)
    place = np.arange(-40, 40.0)
    shift = offsets[0, :, axis] + rates[0] * (times - z.T0)
    expected = 6.0 / np.sqrt(np.exp(0.03 * (place[:, None] + shift)).sum(1))
    seen = best[40] if axis == 0 else best[:, 40]
    held = np.isfinite(seen)
    require(held[-20:].all() and np.allclose(seen[held], expected[held], rtol=0.1))


@NEEDS_TORCH
def test_scan_leaves_out_places_with_little_weight(monkeypatch, on_processor):
    monkeypatch.setattr(z, "HALF", 80)
    half = 80 + 10
    weight = np.ones((3, 2 * half + 1, 2 * half + 1), np.float32)
    weight[:, :, :24] = 0.1
    best, _ = z.scan(np.ones_like(weight), weight, z.T0 + np.arange(3.0), np.zeros((1, 3, 2)), np.array([0.0]))
    require(np.isneginf(best[:, :8]).all() and np.isfinite(best[:, 24:]).all())


def test_mostly_empty_noise_block_is_masked():
    data = np.random.default_rng(1802).normal(0.0, 3.0, (96, 96))
    data[:32, :20] = np.nan
    data[32:64, :10] = np.nan
    _, scatter = z.noise_map(data)
    require(np.isinf(scatter[:32, :32]).all())
    require(np.allclose(scatter[32:64, :32], 3.0, rtol=0.2))


def test_green_images_weigh_a_red_source_less(tmp_path):
    write_frame(tmp_path)
    green = {**ROW, "filtercode": "zg"}
    for old, new in zip(z.names(ROW)[1], z.names(green)[1], strict=True):
        (tmp_path / new).write_bytes((tmp_path / old).read_bytes())
    red = z.frame_maps((tmp_path, ROW, np.zeros(2), 60, CORNER, []))
    out = z.frame_maps((tmp_path, green, np.zeros(2), 60, CORNER, []))
    require(out[1][60, 60] / red[1][60, 60] == pytest.approx(10 ** (-0.8 * z.G_MINUS_R), rel=1e-3))


def test_point_stamp_follows_each_image_weight(tmp_path):
    """A sharp image and a broad one: the stamp follows the weights, and an image of weight zero is never opened."""
    (tmp_path / "frames").mkdir()
    write_frame(tmp_path / "frames")
    broad = {**ROW, "qid": "3"}
    y, x = np.mgrid[-12:13, -12:13]
    wide = np.exp(-(x**2 + y**2) / (2 * 1.7**2)).astype(np.float32)
    fits.PrimaryHDU(wide / wide.sum()).writeto(tmp_path / "frames" / z.names(broad)[1][1])
    rows = [ROW, broad, {**ROW, "qid": "4"}]

    def width(sharp, dull):
        stamp = z.point_stamp(Stub(tmp_path), rows, np.array([sharp, dull, 0.0]))
        require(stamp.max() == pytest.approx(sharp + dull, rel=1e-3))
        return z.gaussian_width(stamp)

    require(width(2.0, 0.0) == pytest.approx(0.85 * 1.01 * math.sqrt(2.0), rel=0.03))
    require(width(0.0, 2.0) == pytest.approx(1.7 * 1.01 * math.sqrt(2.0), rel=0.05))
    require(width(9.0, 1.0) < width(1.0, 1.0) < width(1.0, 9.0))


def test_a_stamp_without_images_has_no_width(tmp_path):
    for weight in (0.0, math.nan):
        with pytest.raises(ValueError, match="no image holds the track"):
            z.point_stamp(Stub(tmp_path), [ROW], np.array([weight]))


class Placed:
    """A geometry whose track is given: one plane position for each image."""

    field = "target"

    def __init__(self, work, path):
        self.work, self.path = work, np.array(path, float)
        self.n0, (self.east, self.north) = N0, z.basis(N0)

    def refit(self, distance, radial):
        return [distance, radial], 0.0

    def ground(self, state, times):
        return self.path


def test_image_weights_follow_noise_and_track(tmp_path):
    (tmp_path / "frames").mkdir()
    write_frame(tmp_path / "frames")
    deep, absent = {**ROW, "qid": "3"}, {**ROW, "qid": "4"}
    old, new = (tmp_path / "frames" / z.names(r)[1][0] for r in (ROW, deep))
    with fits.open(old) as hdus:
        hdus[1].data = hdus[1].data / 2.0
        hdus.writeto(new)
    psf = z.names(ROW)[1][1]
    (tmp_path / "frames" / z.names(deep)[1][1]).write_bytes((tmp_path / "frames" / psf).read_bytes())
    rows = [{**r, "btjd": str(z.T0 + 10.0)} for r in (ROW, deep, absent)]
    still = [0.0, 0.0, 39.0, 0.0, 0.0, 0.0]
    weights = z.image_weights(Placed(tmp_path, [[0, 0], [0, 0], [0, 0]]), rows, still)
    require(weights[1] / weights[0] == pytest.approx(4.0, rel=1e-3) and weights[2] == 0.0)
    # Path, offset and ten days of rate add up to a blank patch of the second image only when all six carry their sign.
    with fits.open(new, mode="update") as hdus:
        wcs = z.WCS(hdus[1].header)
        blank = wcs.all_world2pix(*z.plane_radec(CORNER, np.array([[90.0, -120.0]])), 0)
        px, py = (int(v[0]) for v in blank)
        hdus[1].data[py - 32 : py + 33, px - 32 : px + 33] = np.nan
    ground, offset, rate = np.array([30.0, -40.0]), np.array([20.0, -30.0]), np.array([4.0, -5.0])
    for signs in np.ndindex(2, 2, 2, 2, 2, 2):
        a, b, c = np.where(np.array(signs).reshape(3, 2), -1.0, 1.0)
        path = np.stack([np.zeros(2), a * ground, np.zeros(2)])
        trial = [*(b * offset), 39.0, 0.0, *(c * rate)]
        held = z.image_weights(Placed(tmp_path, path), rows, trial)[1] > 0
        require(held == any(signs))
    require(z.frame_maps((tmp_path / "frames", deep, np.array([90.0, -120.0]), 60, CORNER, []))[2] > 0)


def cells_file(path, home, others):
    head = "cell_x\tcell_y\tlargest_S\tx\ty\tdistance_au\tradial_au_day\trate_east\trate_north\n"
    trial = "\t1\t1\t39.0\t0.0\t0.0\t0.0\n"
    path.write_text(head + "".join(f"{72 * k}\t0\t{s}{trial}" for k, s in enumerate([home, *others])))


def test_verdict_leaves_the_standard_open_without_the_reversed_null(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(z, "along", lambda *_: ([5.0, 5.0], np.ones((17, 17))))
    monkeypatch.setattr(z, "image_weights", lambda *_: None)
    monkeypatch.setattr(z, "point_stamp", lambda *_: np.ones((17, 17)))
    monkeypatch.setattr(z, "gaussian_width", lambda _: 1.5)
    monkeypatch.setattr(z, "load_rows", lambda *_: [])
    np.savez(tmp_path / "target-maps.npz", top=np.zeros(1))
    cells_file(tmp_path / "target-cells.tsv", 20.0, [7.0, 7.2, 7.4, 7.9])
    z.verdict_stage(Stub(tmp_path), None)
    require("reading: above every offset cell; discovery standard not evaluated" in capsys.readouterr().out)
    cells_file(tmp_path / "target-reversed-cells.tsv", 7.0, [7.1, 7.2, 7.3])
    z.verdict_stage(Stub(tmp_path), None)
    require("reading: discovery standard met" in capsys.readouterr().out)


def test_reading_of_the_tests():
    tests = {"above every offset cell": True, "above every reversed cell": True, "point source": np.bool_(True)}
    require(z.reading(tests) == "discovery standard met")
    require("not evaluated" in z.reading({**tests, "above every reversed cell": None}))
    require(z.reading({**tests, "above every reversed cell": False}) == "follow-up target")
    require(z.reading({**tests, "above every reversed cell": None, "point source": False}) == "follow-up target")
    require(z.reading({**tests, "above every offset cell": False}) == "noise")
    for other in (True, False):
        with pytest.raises(ValueError, match="offset null"):
            z.reading({**tests, "above every offset cell": None, "point source": other})
    require("not evaluated" in z.reading({**tests, "point source": None}))


def report_on(tmp_path, best, reverse=False, unblind=True):
    args = argparse.Namespace(reverse=reverse, unblind=unblind, inject=None)
    z.report(Stub(tmp_path), args, best, np.zeros(best.shape, int), [[0, 0, 0, 0, 39.0, 0.0]], np.zeros(1))
    return z.read_cells(next(tmp_path.glob("*-cells.tsv")))


@pytest.mark.parametrize("edge", [np.s_[:, : z.HALF - 250], np.s_[:, z.HALF + 250 :]])
def test_uncovered_cell_is_no_null_observation(tmp_path, capsys, edge):
    best = np.full((2 * z.HALF, 2 * z.HALF), 4.0)
    best[edge] = -np.inf
    require(len(report_on(tmp_path, best)) == 81 - 9)
    require("null cells 71 " in capsys.readouterr().out)


def test_an_invalid_pixel_does_not_drop_its_cell(tmp_path):
    best = np.full((2 * z.HALF, 2 * z.HALF), 4.0)
    best[z.HALF, z.HALF + 72] = np.nan
    cells = report_on(tmp_path, best)
    require(len(cells) == 81 and all(c[0] == 4.0 for c in cells.values()))


def test_report_writes_nothing_without_coverage(tmp_path):
    best = np.full((2 * z.HALF, 2 * z.HALF), 4.0)
    best[z.HALF - 30 : z.HALF + 30, z.HALF - 30 : z.HALF + 30] = -np.inf
    with pytest.raises(ValueError, match="home cell"):
        report_on(tmp_path, best)
    with pytest.raises(ValueError, match="no null cell"):
        report_on(tmp_path, np.full(best.shape, -np.inf))
    require(not list(tmp_path.iterdir()))
    require(len(report_on(tmp_path, best, reverse=True)) == 80)


def test_reversed_home_cell_is_a_null_cell(tmp_path, capsys):
    best = np.full((2 * z.HALF, 2 * z.HALF), -np.inf)
    best[z.HALF, z.HALF] = 5.0
    require(len(report_on(tmp_path, best, reverse=True)) == 1)
    require("null cells 1 " in capsys.readouterr().out)


def test_epochs_are_the_first_middle_and_last_image(monkeypatch):
    times = [z.T0 - 5.0, z.T0 + 1.0, z.T0 + 20.0, z.T0 + 30.0, z.T0 + 45.0]

    def rows(_, sense):
        require(sense == "forward")
        return [{"btjd": str(t)} for t in times]

    monkeypatch.setattr(identity.stack, "load_rows", rows)
    monkeypatch.setattr(identity, "best_path", lambda _, t: np.stack([t, -t], 1))
    geo = argparse.Namespace(radec=lambda xy: (xy[:, 0], xy[:, 1]))
    require(identity.epochs(geo) == [(times[k], times[k], -times[k]) for k in (0, 1, 4)])


class Stub:
    def __init__(self, work, field="target"):
        self.work, self.field = work, field


@pytest.mark.parametrize(
    ("field", "reverse", "unblind", "hidden"),
    [
        ("target", False, False, True),
        ("target", True, False, False),
        ("target", False, True, False),
        ("ccd4", False, False, True),
        ("ccd4", True, False, False),
        ("ccd4", False, True, False),
        ("xv50", False, False, False),
    ],
)
def test_target_cell_stays_withheld_until_unblinded(tmp_path, capsys, field, reverse, unblind, hidden):
    best = np.random.default_rng(63230).normal(4.0, 0.2, (2 * z.HALF, 2 * z.HALF))
    best[z.HALF + 3, z.HALF - 5] = 99.0
    args = argparse.Namespace(reverse=reverse, unblind=unblind, inject=None)
    z.report(Stub(tmp_path, field), args, best, np.zeros(best.shape, int), [[0, 0, 0, 0, 39.0, 0.0]], np.zeros(1))
    text = capsys.readouterr().out + "".join(p.read_text() for p in tmp_path.glob("*.tsv"))
    saved = np.load(next(tmp_path.glob("*-best.npz")))["best"]
    require(("99.0" not in text) == hidden)
    require((saved.max() < 90) == hidden)


def test_reversed_path_keeps_place_and_rate_and_turns_the_rest():
    geo = z.Geometry.__new__(z.Geometry)
    geo.n0, (geo.east, geo.north) = N0, z.basis(N0)
    geo.tess0 = z.palomar(np.array([z.T0]))[0]
    state = [0.0, 0.0, 3e-3, 3e-4, 39.0, 0.0]
    times = z.T0 + np.array([-30.0, -0.5, 0.0, 0.5, 30.0])
    ahead, back = geo.ground(state, times), geo.ground(state, times, reverse=True)
    require(back[2] == pytest.approx(ahead[2], abs=1e-6))
    line = ahead[2] + np.outer(times - z.T0, ahead[3] - ahead[1])
    require(ahead + back == pytest.approx(2 * line, abs=1e-6))
    require(np.abs(ahead - line).max() > 30)


def test_each_target_draws_its_bodies_from_its_own_seed():
    def drawn(field):
        geo = argparse.Namespace(field=field, near=20.0, far=60.0, member=lambda distance, radial: (distance, radial))
        return [(c, tuple(o), tuple(r), s) for c, o, r, s in z.bodies_for(geo, z.MAGNITUDES[1])]

    require(len(drawn("ccd4")) == z.BODIES)
    require(drawn("ccd4") == drawn("ccd4"))
    require(drawn("target") == drawn("xv50"))
    require(not {b[1] for b in drawn("ccd4")} & {b[1] for b in drawn("target")})
    require(not {b[1] for b in drawn("far")} & {b[1] for b in drawn("ccd4")})


def test_cells_do_not_touch_the_home_disc():
    others = [c for c in z.cells() if c != (0.0, 0.0)]
    require(len(others) == 80)
    require(min(math.hypot(*c) for c in others) > 2 * z.RADIUS)
    require(z.HALF >= z.CELL * z.CELLS + z.RADIUS)


def test_tail_probability_follows_an_exponential():
    null = 7.0 + np.random.default_rng(42244).exponential(0.4, 4000)
    middle = float(np.median(null))
    require(z.tail_probability(null, middle) == pytest.approx(0.5))
    require(z.tail_probability(null, middle + 2.0) == pytest.approx(0.5 * math.exp(-5.0), rel=0.3))


def test_width_of_a_gaussian_stamp():
    y, x = np.mgrid[-8:9, -8:9]
    require(z.gaussian_width(5 * np.exp(-((x - 0.4) ** 2 + y**2) / (2 * 1.7**2)) + 0.3) == pytest.approx(1.7, rel=1e-3))


def test_withheld_cell_reads_as_none(tmp_path):
    path = tmp_path / "cells.tsv"
    head = "cell_x\tcell_y\tlargest_S\tx\ty\tdistance_au\tradial_au_day\trate_east\trate_north\n"
    path.write_text(head + "0\t0\twithheld" + 6 * "\t-" + "\n72\t0\t7.5\t70\t1\t39.0\t0.001\t0.1\t0.2\n")
    require(z.read_cells(path) == {(0.0, 0.0): None, (72.0, 0.0): (7.5, [70.0, 1.0, 39.0, 0.001, 0.1, 0.2])})


def test_sexagesimal_keeps_the_sign_and_the_seconds():
    require(identity.sexagesimal(39.674290) == "39-40-27.44")
    require(identity.sexagesimal(-0.5) == "M00-30-00.00")


def test_stacked_flux_and_its_error():
    s, flux, error = identity.stacked(np.array([8.0, 2.0]), np.array([4.0, 1.0]))
    require((s, flux, error) == pytest.approx((math.sqrt(20.0), 2.0, 5**-0.5)))


def test_spread_of_a_map_reads_shared_noise_and_not_a_bright_source():
    rng = np.random.default_rng(2218)
    weight = np.full((120, 120), 4.0)
    weight[:20] = 0.0
    top = 2.0 * rng.normal(size=weight.shape)
    top[60:64, 60:64] += 200.0
    require(z.spread_of(top, weight) == pytest.approx(1.0, abs=0.05))
    require(z.spread_of(5.4 * top, weight) == pytest.approx(5.4, rel=0.05))
    require(z.spread_of(top, np.zeros_like(weight)) == math.inf)


def test_images_carry_the_weight_the_stack_gives_their_night():
    nights = [np.array([0, 1, 2]), np.array([3]), np.array([], int)]
    out = z.as_stacked([1.0, 1.0, 2.0, 5.0], nights, [0.4, 5.0, 0.0])
    require(out == pytest.approx([0.1, 0.1, 0.2, 5.0]))


@pytest.mark.parametrize(("code", "calls"), [(503, 3), (404, 1)])
def test_a_query_is_asked_again_after_a_failure_and_not_after_a_refusal(monkeypatch, code, calls):
    seen = []

    def refuse(url):
        seen.append(z.urllib.error.HTTPError(url, code, "", None, io.BytesIO()))
        raise seen[-1]

    monkeypatch.setattr(z, "get", refuse)
    with pytest.raises(z.urllib.error.HTTPError):
        z.asked("u", tries=3, wait=0)
    for error in seen:
        error.close()
    require(len(seen) == calls)


def test_the_camera_3_field_is_measured_and_shares_no_bar():
    require("cam3" in z.MEASURED and "cam3" in z.BLIND and "cam3" not in z.PAIRED)
    require(set(z.PAIRED) <= set(z.MEASURED))
