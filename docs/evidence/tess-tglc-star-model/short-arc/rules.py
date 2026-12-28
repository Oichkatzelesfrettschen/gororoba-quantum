"""Track rules of the short-arc search: the duplicate rule, the 3 px matcher and the seam rule.

A track is a list of peaks, one a window, each with window, x, y (mosaic pixels at the window center), vx, vy (px/d)
and score. The module reads track data alone.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import numpy as np

MATCH_PX = 3.0
SEAM_PX, SEAM_VY = 4.0, 1.8

Track = Sequence[dict[str, Any]]


def same(a: Track, b: Track, radius: float, speed: float) -> bool:
    """Whether two tracks are one source.

    Their windows lie 2 or fewer indices apart, and over the peak pairs at the smallest index difference the median
    position difference (the other peak moved to this window's center with its own velocity) is radius px or less and
    the median velocity difference is speed px/d or less.
    """
    gap = min(abs(p["window"] - q["window"]) for p in a for q in b)
    if gap > 2:
        return False
    distance, velocity = [], []
    for p in a:
        for q in b:
            k = p["window"] - q["window"]
            if abs(k) == gap:
                distance.append(np.hypot(q["x"] + q["vx"] * k - p["x"], q["y"] + q["vy"] * k - p["y"]))
                velocity.append(np.hypot(q["vx"] - p["vx"], q["vy"] - p["vy"]))
    return bool(np.median(distance) <= radius and np.median(velocity) <= speed)


def merge(tracks: Sequence[Track], radius: float, speed: float) -> list[int]:
    """Indices of the surviving tracks: of two tracks of one source the higher top score, then the longer, stays."""
    order = sorted(range(len(tracks)), key=lambda i: (-max(p["score"] for p in tracks[i]), -len(tracks[i]), i))
    keep: list[int] = []
    for i in order:
        if not any(same(tracks[j], tracks[i], radius, speed) for j in keep):
            keep.append(i)
    return sorted(keep)


def match_body(distance: np.ndarray) -> tuple[int, bool]:
    """The body nearest a track and whether it matches, from (bodies, peaks) distances in pixels.

    The body with the most peaks within MATCH_PX matches when it holds half of the peaks or more.
    """
    hits = (distance <= MATCH_PX).sum(1)
    i = int(hits.argmax())
    return i, bool(2 * hits[i] >= distance.shape[1])


def seam_rows(tiles: Sequence[dict[str, Any]], first_row: int) -> np.ndarray:
    """Mosaic rows at which a tile of the star-model residual starts; tile bottoms and first_row are detector rows."""
    return np.array(sorted({tile["bottom"] - first_row for tile in tiles}))


def seam_distance(y: float, rows: np.ndarray) -> float:
    return float(np.abs(rows - y).min())


def on_seam(track: Track, rows: np.ndarray) -> bool:
    """Whether the median row lies within SEAM_PX of a seam row and the median row velocity is SEAM_VY or less."""
    y = float(np.median([p["y"] for p in track]))
    vy = float(np.median([p["vy"] for p in track]))
    return seam_distance(y, rows) <= SEAM_PX and abs(vy) <= SEAM_VY
