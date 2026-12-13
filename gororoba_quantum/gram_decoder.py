"""Decode second Gram moments from selector 3, selector 2, reference, data.

Scores and Walsh coefficients are signed counts. Labels enter evaluation only.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

WORDS = tuple(f"{i:04b}" for i in range(16))
INDEX = {word: i for i, word in enumerate(WORDS)}
WALSH = tuple(tuple((-1) ** (x & mask).bit_count() for x in range(16)) for mask in range(16))
SELECTOR, JOINT = 12, 15
RULES = ("original", "agreement", "vote")


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def transform(values: Sequence[int]) -> tuple[int, ...]:
    """The same transform inverts the spectrum after division by 16."""
    require(len(values) == 16 and all(type(x) is int for x in values), "expected sixteen integers")
    return tuple(sum(a * b for a, b in zip(row, values, strict=True)) for row in WALSH)


@dataclass(frozen=True)
class Decoded:
    spectrum: tuple[int, ...]
    scores: tuple[int, int, int]
    abstentions: int
    forbidden: int
    residual: int

    @property
    def labels(self) -> tuple[str, ...]:
        return tuple("aligned" if s > 0 else "misaligned" if s < 0 else "tie" for s in self.scores)


def decode(counts: Sequence[int]) -> Decoded:
    """Return three decisions and the squared distance to the nearest ideal mixture times 64 n²."""
    w = transform(counts)
    n = w[0]
    require(n > 0 and min(counts) >= 0, "invalid histogram")
    s, h = w[SELECTOR], w[JOINT]
    vote = (s - h) // 2
    original = 8 * sum(counts[:4]) - 3 * n
    require(original == 2 * (w[4] + w[8] + s) - n, "selector ordering")
    # The ideal law has only masks 0, 12 and 15. Project the last two onto their simplex.
    twice = min(2 * n, max(0, n + s - h))
    residual = sum((2 * v) ** 2 for i, v in enumerate(w) if i not in (0, SELECTOR, JOINT))
    residual += (2 * s - twice) ** 2 + (2 * h - 2 * n + twice) ** 2
    return Decoded(w, (original, 2 * s - n, vote), (n + w[3]) // 2, (n + w[3] - s - h) // 4, residual)


def words_to_indices(words: Sequence[str]) -> np.ndarray:
    require(
        isinstance(words, Sequence) and not isinstance(words, (str, bytes, bytearray)) and len(words) > 0,
        "missing shot list",
    )
    try:
        return np.fromiter((INDEX[word] for word in words), dtype=np.uint8, count=len(words))
    except (KeyError, TypeError) as exc:
        raise ValueError("invalid four-bit register") from exc


def decode_words(words: Sequence[str]) -> Decoded:
    return decode(np.bincount(words_to_indices(words), minlength=16).tolist())


def scan(indices: np.ndarray, aligned: bool, widths: Sequence[int]) -> dict[str, dict[str, list[int]]]:
    """Count wrong and tied sliding decisions and retain the smallest signed score and first offset."""
    require(
        indices.ndim == 1
        and indices.dtype == np.uint8
        and 0 < len(indices) <= np.iinfo(np.int64).max // 10
        and int(indices.max()) < 16,
        "invalid indices",
    )
    require(
        type(aligned) is bool
        and bool(widths)
        and all(type(k) is int and 0 < k <= len(indices) for k in widths)
        and len(set(widths)) == len(widths),
        "invalid scan",
    )
    x = indices.astype(np.int64)
    # Each integer increment has magnitude at most five.
    parity = np.where(((x >> 3) ^ (x >> 2)) & 1, -1, 1)
    scores = np.array([8 * (x < 4) - 3, 2 * parity - 1, parity * ((x ^ (x >> 1)) & 1)])
    sums = np.pad(np.cumsum(scores if aligned else -scores, axis=1, dtype=np.int64), ((0, 0), (1, 0)))
    result = {}
    for width in widths:
        margins = sums[:, width:] - sums[:, :-width]
        result[str(width)] = {
            rule: [int((v < 0).sum()), int((v == 0).sum()), int(v.min()), int(v.argmin())]
            for rule, v in zip(RULES, margins, strict=True)
        }
    return result


def diagnostics(histograms: Sequence[Sequence[int]], aligned: bool) -> dict[str, object]:
    """Separate pooled distortion from placement dispersion with equal exposure."""
    cells = [decode(row) for row in histograms]
    require(bool(cells) and len({x.spectrum[0] for x in cells}) == 1, "unequal exposures")
    pooled = decode([sum(row) for row in zip(*histograms, strict=True)])
    w = pooled.spectrum
    n = w[0]
    label_mask = SELECTOR if aligned else JOINT
    # Parseval on sixteen outcomes gives 16 * squared Euclidean distance.
    squared = sum((v - (n if i == label_mask else 0)) ** 2 for i, v in enumerate(w) if i)
    scatter = [len(cells) * sum(x.spectrum[i] ** 2 for x in cells) - v * v for i, v in enumerate(w)]
    require(min(scatter) >= 0, "negative dispersion")
    return dict(
        words=n,
        walsh=list(w),
        forbidden=pooled.forbidden,
        abstentions=pooled.abstentions,
        signed_scores=[(1 if aligned else -1) * v for v in pooled.scores],
        distance_16n2=squared,
        nearest_mixture_64n2=pooled.residual,
        dispersion_n2=scatter,
    )
