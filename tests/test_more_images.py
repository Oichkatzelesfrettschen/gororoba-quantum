"""The record and the verdict of the null tracks on further images, and the bytes of a row of an image cube."""

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/injections-moving-sun"
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[3] / "gororoba_quantum")]

import more_images as mi  # noqa: E402


def rows(passing: dict[str, int], images: int = 16, tracks: int = 1000) -> list[dict[str, Any]]:
    return [
        {"key": key, "image": n, "p": 0.001 if k < count else 0.5, "p_one": 0.001 if k < count else 0.5, "extent": k}
        for key, count in passing.items()
        for n in range(images)
        for k in range(tracks)
    ]


@pytest.mark.parametrize(
    ("share", "holds", "again"), [(6, True, False), (9, True, True), (12, False, True), (13, False, False)]
)
def test_the_rate_and_the_extension_follow_the_committed_rule(share: int, holds: bool, again: bool) -> None:
    got = mi.score(rows({"73-1-4": share, "73-1-3": share}, images=8))
    for key in ("73-1-4", "73-1-3"):
        if (got[key]["F3"], got[key]["read_the_next_eight"]) != (holds, again):
            raise AssertionError(got[key])
    if mi.score(rows({"73-1-4": share, "73-1-3": share}))["73-1-4"]["read_the_next_eight"]:
        raise AssertionError("the extension is read once")


def test_few_images_give_no_verdict() -> None:
    got = mi.score(rows({"73-1-4": 9, "73-1-3": 9}, images=5))
    if got["73-1-4"]["verdict"] is not None:
        raise AssertionError(got)


def test_the_retained_record_gives_the_reported_rates() -> None:
    record = json.loads((HERE / "best-member/more-images.json").read_text())
    if len(record["images"]) != 32 or len({image["cube_sha256"] for image in record["images"]}) != 32:
        raise AssertionError("sixteen different fields for each chip")
    corners = mi.places()
    if any(tuple(image["corner"]) != corners[image["key"]][image["image"]] for image in record["images"]):
        raise AssertionError("a field off the draw")
    got = mi.score(mi.tracks_of(record))
    for key, mean in (("73-1-4", 0.0072), ("73-1-3", 0.0081)):
        if not (got[key]["F2"] and got[key]["F3"] and got[key]["F4"]) or round(got[key]["all"]["eight"][0], 4) != mean:
            raise AssertionError(got[key])


def test_both_ends_of_the_extension_band_are_read_again() -> None:
    for share, again in ((15, True), (25, True), (14, False), (26, False)):
        got = mi.score(rows({"73-1-4": share, "73-1-3": share}, images=8, tracks=2000))
        if got["73-1-4"]["read_the_next_eight"] is not again:
            raise AssertionError((share, got["73-1-4"]))


def test_an_image_without_a_score_is_reported_and_left_out() -> None:
    some = rows({"73-1-4": 9, "73-1-3": 9})
    for r in some:
        if r["image"] < 9:
            r["extent"] = None
    got = mi.score(some)["73-1-4"]
    if (len(got["scored"]), got["images"], got["read_the_next_eight"]) != (16, 7, False) or got["scored"][0] != 0:
        raise AssertionError(got)


def test_the_bootstrap_limit_is_wider_on_skewed_shares() -> None:
    even, skewed = np.linspace(0.002, 0.012, 16), np.array([0.002] * 14 + [0.01, 0.03])
    if abs(mi.skewed_limit(even) - mi.limits(even)[2]) > 0.0004 or mi.skewed_limit(skewed) < mi.limits(skewed)[2]:
        raise AssertionError((mi.skewed_limit(even), mi.limits(even), mi.skewed_limit(skewed), mi.limits(skewed)))


def test_a_row_is_the_bin_means_of_its_range_of_bytes(monkeypatch: pytest.MonkeyPatch) -> None:
    frames, wide, high, at = 5, 7, 3, 5760
    flux = np.arange(high * wide * frames, dtype=np.float32).reshape(high, wide, frames)
    flux[1, 2, 0], flux[1, 3, :2] = np.nan, np.nan
    data = b"h" * at + np.stack([flux, -flux], axis=-1).astype(">f4").tobytes()
    monkeypatch.setattr(mi, "read_bytes", lambda path, first, last: data[first : last + 1])
    plan = {"at": at, "frames": frames, "wide": wide, "bins": [np.array([0, 1]), np.array([2, 4])]}
    got = mi.row(("cube", plan, 2, 2, 4))  # one-based column and row
    pixels = flux[1, 1:5]
    bins = ([0, 1], [2, 4])
    want = np.array([[np.nanmean(x[b]) if np.isfinite(x[b]).any() else np.nan for x in pixels] for b in bins])
    if not np.array_equal(got, want.astype(np.float32), equal_nan=True):
        raise AssertionError((got, want))
