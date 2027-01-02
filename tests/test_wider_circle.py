"""The choice of the radius and the gain with the body as the unit (wider_circle.py), without a card."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
for part in ("docs/evidence/tess-tglc-star-model", "docs/evidence/tess-tglc-star-model/injections-moving-sun"):
    sys.path.insert(0, str(ROOT / part))
import wider_circle as wc  # noqa: E402


def row(member: int, **p: float) -> dict[str, Any]:
    return {
        "key": "a",
        "member": member,
        "peak": {"x": 1},
        "radii": {k[1:].replace("_", "."): {"p": v} for k, v in p.items()},
    }


def require(holds: bool) -> None:
    if not holds:
        raise AssertionError


def test_the_radius_with_most_passes_is_chosen_and_the_smaller_of_two_alike() -> None:
    rows = [row(0, r1=0.5, r1_5=0.001, r2=0.001, r3=0.5), row(1, r1=0.001, r1_5=0.001, r2=0.001, r3=0.5)]
    require(wc.choose(rows) == "1.5")
    rows.append(row(2, r1=0.5, r1_5=0.5, r2=0.0082, r3=0.5))
    require(wc.choose(rows) == "2")
    rows[2]["peak"] = None
    require(wc.choose(rows) == "1.5")


def test_the_gain_counts_a_body_once() -> None:
    won, lost, same = (row(i, r1=a, r2=b) for i, (a, b) in enumerate(((0.5, 0.0), (0.0, 0.5), (0.0, 0.0))))
    mean, low = wc.gain_of_bodies([won, same, same, same], [won, same, same, same], "2")
    require(mean == pytest.approx(0.25))
    require(low == pytest.approx(0.25 - 1.645 * 0.5 / 2))
    require(wc.gain_of_bodies([won, lost], [won, lost], "2")[0] == 0)
    with pytest.raises(SystemExit):
        wc.gain_of_bodies([won, lost], [lost, won], "2")
