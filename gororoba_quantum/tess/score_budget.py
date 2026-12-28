"""The factors of a shift-and-stack score, for the diagnosis of a change to the search.

The response of the robust score of a known track to a body of A e/s injected on it, at the weights of the injected
images, is

    Z = (U1 - U0) / sqrt(kappa W1) / null_width = Z0 * coverage * variance * kept * clip / (null_width * sqrt(kappa)),

U the summed score images and W the summed weights without (0) and with (1) the body. The increase of the track's own
score, U1 / sqrt(kappa W1) - U0 / sqrt(kappa W0) over the null width, equals Z when the injection leaves the weights
unchanged; ScoreBudget carries both.

Z0 is the white-noise limit A sqrt(sum_t sum_p k_p^2 / d_p^2), d the bin-to-bin noise of a pixel and k the matched
kernel. Each later factor is the ratio of two consecutive partial scores, so the product telescopes to Z exactly and a
lost score names the step that lost it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, fields

import numpy as np

from .blind_search import MAD_TO_SIGMA, huber_kappa


@dataclass(frozen=True)
class ScoreBudget:
    """One injected body. score is the product of the six factors with 1 / sqrt(kappa); increase is the change of the
    track's own normalized score, which differs from score by the change of the weights."""

    score: float
    white: float
    coverage: float
    variance: float
    kept: float
    clip: float
    null_width: float
    increase: float


def bin_noise(cube: np.ndarray) -> np.ndarray:
    """Noise of one bin per pixel from differences of consecutive filled bins; slow structure cancels."""
    filled = cube[np.isfinite(cube).any(axis=(1, 2))]
    if len(filled) < 3:
        raise ValueError("bin noise needs at least three filled bins")
    steps = np.abs(np.diff(filled, axis=0))
    seen = np.isfinite(steps).any(axis=0)
    noise = np.full(seen.shape, np.nan)
    noise[seen] = MAD_TO_SIGMA * np.nanmedian(steps[:, seen], axis=0) / math.sqrt(2.0)
    return noise


def score_budget(
    plain: tuple[np.ndarray, np.ndarray, np.ndarray],
    injected: tuple[np.ndarray, np.ndarray, np.ndarray],
    white_weight: np.ndarray,
    track: np.ndarray,
    amplitude: float,
    null_width: float,
) -> ScoreBudget:
    """The budget of one body.

    plain and injected are (F, W, U) of tess.blind_search.matched_filter and score_images without and with the body.
    white_weight[y, x] is sum_p k_p^2 / d_p^2 about the pixel; track[t] = (x, y); null_width is the standard deviation
    of the normalized score at places without a body.
    """
    if not (amplitude > 0 and null_width > 0 and math.isfinite(amplitude) and math.isfinite(null_width)):
        raise ValueError("amplitude and null width must be finite and positive")
    if len(track) != len(plain[0]):
        raise ValueError("the track needs one position per bin")
    t = np.arange(len(track))
    x, y = np.rint(np.asarray(track)).astype(np.int64).T
    ny, nx = white_weight.shape
    if x.min() < 0 or y.min() < 0 or x.max() >= nx or y.max() >= ny:
        raise ValueError("the track leaves the images")
    f0, w0, u0 = (a[t, y, x] for a in plain)
    f1, w1, u1 = (a[t, y, x] for a in injected)
    used = (w0 > 0) & (w1 > 0)
    limit = white_weight[y, x]
    all_white, used_white, weight = float(limit.sum()), float(limit[used].sum()), float(w1[used].sum())
    signal, clipped = float((f1 - f0)[used].sum()), float((u1 - u0)[used].sum())
    if not (used_white > 0 and weight > 0 and signal > 0):
        raise ValueError("the track carries no support or no signal")
    plain_weight = float(w0[used].sum())
    if not plain_weight > 0:
        raise ValueError("the track carries no weight without the body")
    own = float(u1[used].sum()) / math.sqrt(weight) - float(u0[used].sum()) / math.sqrt(plain_weight)
    return ScoreBudget(
        score=clipped / math.sqrt(huber_kappa() * weight) / null_width,
        white=amplitude * math.sqrt(all_white),
        coverage=math.sqrt(used_white / all_white),
        variance=math.sqrt(weight / used_white),
        kept=signal / (amplitude * weight),
        clip=clipped / signal,
        null_width=null_width,
        increase=own / math.sqrt(huber_kappa()) / null_width,
    )


def leading_loss(before: ScoreBudget, after: ScoreBudget) -> tuple[str, dict[str, float]]:
    """The factor that lost most between two budgets of one body, and each factor's share of log(after / before)."""
    shares = {}
    for field in fields(ScoreBudget)[1:7]:
        ratio = getattr(after, field.name) / getattr(before, field.name)
        if not ratio > 0:
            raise ValueError(f"{field.name} is not positive in both budgets")
        shares[field.name] = -math.log(ratio) if field.name == "null_width" else math.log(ratio)
    return min(shares, key=lambda name: shares[name]), shares
