"""Split the change of the calibrated score from inverse-variance to Huber weights into its signal and its scatter part.

Usage: python score_split.py [--check]

A calibrated score is (S/N of the track less the median S/N of the 84 offset tracks) / (1.4826 times the median
absolute deviation of those). "Signal" takes the numerator of the Huber estimate over the scatter of the
inverse-variance one, and "scatter" the reverse. The ratio of the two whole scores is the product of the two parts.
Writes score-split.tsv beside this file for the ED138 runs at lags to 5 days.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
from tess.gls_photometry import huber_track_amplitude, ivw_matched_amplitude  # noqa: E402

RUNS = ("ed138-12-gls", "ed138-39-gls", "ed138-66-gls", "ed138-104-gls")


def parts(snr: np.ndarray) -> tuple[float, float]:
    """Numerator and scatter of a score; snr holds the track, its 84 offsets and the reversed track."""
    null = snr[1:85]
    middle = float(np.median(null))
    return float(snr[0]) - middle, 1.4826 * float(np.median(np.abs(null - middle)))


def split(plain: np.ndarray, robust: np.ndarray) -> list[float]:
    """The four scores: both plain, both robust, robust signal alone, robust scatter alone."""
    (a, s), (b, t) = parts(plain), parts(robust)
    return [a / s, b / t, b / s, a / t]


def table() -> str:
    head = ["run", "inverse_variance", "huber", "huber_signal_alone", "huber_scatter_alone"]
    lines = ["\t".join([*head, "ratio", "ratio_signal", "ratio_scatter"])]
    for run in RUNS:
        with np.load(HERE.parent / "gls-bins" / f"{run}.npz") as held:
            tracks = list(zip(held["amplitudes"], held["variances"], strict=True))
        plain = np.array([ivw_matched_amplitude(a, v).snr for a, v in tracks])
        robust = np.array([huber_track_amplitude(a, v).snr for a, v in tracks])
        scores = split(plain, robust)
        lines.append("\t".join([run, *(f"{s:.3f}" for s in scores), *(f"{s / scores[0]:.3f}" for s in scores[1:])]))
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if argv not in ([], ["--check"]):
        raise SystemExit(__doc__)
    text, path = table(), HERE / "score-split.tsv"
    if argv:
        same = path.read_text() == text
        print("the retained table" if same else "NOT the retained table")
        return int(not same)
    path.write_text(text)
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
