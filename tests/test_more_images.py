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
    if got["read_the_next_eight"] is not again or any(got[key]["F3"] is not holds for key in ("73-1-4", "73-1-3")):
        raise AssertionError(got)
    if mi.score(rows({"73-1-4": share, "73-1-3": share}))["read_the_next_eight"]:
        raise AssertionError("the extension is read once")


@pytest.mark.parametrize(("four", "three"), [(9, 13), (13, 9), (9, 2)])
def test_one_chip_in_the_band_sends_both_to_the_next_eight(four: int, three: int) -> None:
    if not mi.score(rows({"73-1-4": four, "73-1-3": three}, images=8))["read_the_next_eight"]:
        raise AssertionError((four, three))


def test_the_checks_of_the_fetch_name_the_fields_of_the_record() -> None:
    checks = json.loads((HERE / "best-member/more-images-checks.json").read_text())
    record = json.loads((HERE / "best-member/more-images.json").read_text())
    scored = {(image["key"], image["image"]): image["cube_sha256"] for image in record["images"]}
    if any(scored[x["key"], x["image"]] != x["cube_sha256"] for x in checks["tesscut"]) or len(checks["tesscut"]) != 4:
        raise AssertionError("a field of TESScut differs from the one of the bucket")
    for key, digest in checks["held"].items():
        source = HERE.parent / "blind-s19-candidate/cross-sector" / key / "provenance.json"
        if json.loads(source.read_text())["fetch"]["cube_sha256"] != digest:
            raise AssertionError(key)


def test_both_limits_miss_more_than_their_nominal_rate_on_shares_as_skewed_as_those_of_chip_4() -> None:
    got = mi.score(mi.tracks_of(json.loads((HERE / "best-member/more-images.json").read_text())))
    shares = np.array(got["73-1-4"]["all"]["eight_by_image"])
    for plain, bootstrap in mi.misses(shares, samples=1000, resamples=400).values():
        if not 0.025 < bootstrap < plain:
            raise AssertionError((plain, bootstrap))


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
    table = {
        ("73-1-4", "all"): ((0.72, 0.41, 1.02), (0.98, 0.68, 1.27), 1.21),
        ("73-1-4", "wide"): ((0.47, 0.21, 0.74), (0.73, 0.39, 1.06), 0.82),
        ("73-1-3", "all"): ((0.81, 0.51, 1.12), (1.18, 0.83, 1.52), 1.12),
        ("73-1-3", "wide"): ((0.73, 0.36, 1.11), (1.12, 0.72, 1.53), 1.20),
    }
    for (key, name), (eight, first, upper) in table.items():
        some = got[key][name]
        found = 100 * np.array([*some["eight"], *some["first"], some["eight_upper_bootstrap"]])
        if np.abs(found - [*eight, *first, upper]).max() > 0.005 + 1e-9:
            raise AssertionError((key, name, found))
    if not got["F6"] or got["73-1-3"]["scored"] == [1000] * 16 or sum(got["73-1-3"]["scored"]) != 15988:
        raise AssertionError(got)


def test_fields_in_the_columns_of_the_held_one_pass_the_reported_shares() -> None:
    record = json.loads((HERE / "best-member/more-images.json").read_text())
    got = mi.score(mi.tracks_of(record))
    for key, column, want in (("73-1-4", 45, (3, 1.43, 0.55)), ("73-1-3", 1875, (2, 1.35, 0.74))):
        there = np.array([image["corner"][0] == column for image in record["images"] if image["key"] == key])
        shares = 100 * np.array(got[key]["all"]["eight_by_image"])
        found = (int(there.sum()), round(float(shares[there].mean()), 2), round(float(shares[~there].mean()), 2))
        if found != want:
            raise AssertionError((key, found))


def test_both_ends_of_the_extension_band_are_read_again() -> None:
    for share, again in ((15, True), (25, True), (14, False), (26, False)):
        got = mi.score(rows({"73-1-4": share, "73-1-3": share}, images=8, tracks=2000))
        if got["read_the_next_eight"] is not again:
            raise AssertionError((share, got))


def test_an_image_without_a_score_is_reported_and_left_out() -> None:
    some = rows({"73-1-4": 9, "73-1-3": 9})
    for r in some:
        if r["image"] < 9:
            r["extent"] = None
    got = mi.score(some)["73-1-4"]
    if (len(got["scored"]), got["images"]) != (16, 7) or got["scored"][0] != 0:
        raise AssertionError(got)
    if mi.score(some)["read_the_next_eight"]:
        raise AssertionError("sixteen images were read already")


def test_an_uncovered_field_is_reported_and_left_out() -> None:
    some = [r for r in rows({"73-1-4": 9, "73-1-3": 9}, images=8) if (r["key"], r["image"]) != ("73-1-4", 3)]
    got = mi.score(some + mi.uncovered("73-1-4", 3))["73-1-4"]
    if got["images"] != 7 or got["scored"][3] != 0 or len(got["scored"]) != 8:
        raise AssertionError(got)


def test_each_prediction_can_fail() -> None:
    many = mi.score(rows({"73-1-4": 20, "73-1-3": 20}))["73-1-4"]
    if many["F2"] or many["F3"] or not many["F4"]:  # The passes are the tracks of the least extent.
        raise AssertionError(many)
    wide = rows({"73-1-4": 9, "73-1-3": 9})
    for r in wide:
        r["extent"] = 999 - r["extent"]
    if mi.score(wide)["73-1-4"]["F4"] or not mi.score(wide)["73-1-4"]["F2"]:
        raise AssertionError("the wide tracks pass twice as often")
    if mi.score(rows({"73-1-4": 4, "73-1-3": 9}))["F6"] or not mi.score(rows({"73-1-4": 5, "73-1-3": 9}))["F6"]:
        raise AssertionError("F6 asks for half a percent on chip 4")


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
