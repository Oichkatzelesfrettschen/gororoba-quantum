"""The record and the verdict of the null tracks on further images, and the byte layout of an image cube."""

import json
import sys
from pathlib import Path
from typing import Any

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


@pytest.mark.parametrize(("share", "holds", "again"), [(6, True, False), (9, True, True), (12, False, True)])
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
