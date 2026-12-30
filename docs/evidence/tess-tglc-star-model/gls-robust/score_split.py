"""Split the change of the calibrated score from inverse-variance to Huber weights into its signal and its scatter part.

Usage: python score_split.py [--check]

A score here is (amplitude of the track less the median amplitude of the 84 offset tracks) / (1.4826 times the median
absolute deviation of those), in one flux unit for both estimates. The S/N of the two carry different normalizations, so
a split of their S/N would depend on that choice. The ratio of the Huber score to the plain one is the ratio of the
signals times the ratio of the plain scatter to the Huber scatter. The second line of each run leaves out, on every
track, the bin with the largest share of the forward track's weighted sum. Writes score-split.tsv beside this file.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
import parallel  # noqa: E402
from tess.gls_photometry import huber_track_amplitude, ivw_matched_amplitude  # noqa: E402

RUNS = ("ed138-12-gls", "ed138-39-gls", "ed138-66-gls", "ed138-104-gls")


def parts(values: np.ndarray) -> tuple[float, float]:
    """Signal and scatter of a score; values holds the track, its 84 offsets and the reversed track."""
    null = values[1:85]
    middle = float(np.median(null))
    return float(values[0]) - middle, 1.4826 * float(np.median(np.abs(null - middle)))


def split(plain: np.ndarray, robust: np.ndarray) -> list[float]:
    """Plain score, Huber score, their ratio, and its signal and scatter parts."""
    (a, s), (b, t) = parts(plain), parts(robust)
    return [a / s, b / t, (b / t) / (a / s), b / a, s / t]


def line(name: str, amplitudes: np.ndarray, variances: np.ndarray) -> str:
    plain = [ivw_matched_amplitude(a, v) for a, v in zip(amplitudes, variances, strict=True)]
    robust = [huber_track_amplitude(a, v) for a, v in zip(amplitudes, variances, strict=True)]
    whole = [split(np.array([r.snr for r in side]), np.array([r.snr for r in side]))[0] for side in (plain, robust)]
    flux = split(np.array([r.amplitude for r in plain]), np.array([r.amplitude for r in robust]))
    return "\t".join([name, *(f"{x:.3f}" for x in (*whole, *flux))])


def both(run: str) -> list[str]:
    """The line of a run with every bin, and the one without its heaviest."""
    with np.load(HERE.parent / "gls-bins" / f"{run}.npz") as held:
        amplitudes, variances = held["amplitudes"], held["variances"]
    share = np.nan_to_num(amplitudes[0] / variances[0], nan=0.0, posinf=0.0, neginf=0.0)
    heavy = int(share.argmax())
    without = amplitudes.copy()
    without[:, heavy] = np.nan
    name = f"{run}\twithout {heavy} ({share[heavy] / share.sum():.3f} of the sum)"
    return [line(f"{run}\tall", amplitudes, variances), line(name, without, variances)]


def table() -> str:
    head = [
        "run",
        "bins",
        "published_plain",
        "published_huber",
        "plain",
        "huber",
        "ratio",
        "signal_part",
        "scatter_part",
    ]
    return "\n".join(["\t".join(head), *(x for pair in parallel.ordered_map(both, RUNS) for x in pair)]) + "\n"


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
