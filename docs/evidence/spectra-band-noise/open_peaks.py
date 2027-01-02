"""What the fitted law takes from the open peaks: written after band_scan.py had run, to explain and not to test.

Each pulsar is read at its highest peak without red noise and at the peak nearest the period that was reported open.

open_peaks.py NANOGRAV --out FILE
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import band_scan as bs  # noqa: E402

import parallel  # noqa: E402
from spectra import band_noise, timing  # noqa: E402

NONE = (band_noise.AMPLITUDES[0], 0.0)  # a law too weak to matter


def peaks(item: tuple[str, str]) -> list[dict[str, Any]]:
    release, name = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    band = bs.nanograv_band(Path(release), name)
    data = band.marginal.data
    reading = band.read(data.residual[:, None])
    law = band.fit(reading.waves[:, 0])
    without = band.scan(reading, NONE)[:, 0]
    near = np.where(np.abs(1 / band.grid - bs.OPEN[name]) < 1.5, without, np.nan)
    return [
        peak(band, name, reading, law, without, at) for at in sorted({int(np.nanargmax(x)) for x in (without, near)})
    ]


def peak(
    band: band_noise.BandNoise,
    name: str,
    reading: band_noise.Reading,
    law: tuple[float, float],
    without: np.ndarray,
    at: int,
) -> dict[str, Any]:
    data = band.marginal.data
    wave = timing.quadratures(data.days, band.grid[at])
    left = band.marginal.inner(wave, data.residual[:, None])[:, 0]
    clean = band.read((data.residual - wave @ np.linalg.solve(band.gram(wave, NONE), left))[:, None])
    second = band.fit(clean.waves[:, 0])
    return {
        "pulsar": name,
        "period_days": float(1 / band.grid[at]),
        "statistic_without_red_noise": float(without[at]),
        "law": law,
        "gain": band.log_likelihood(reading.waves[:, 0], law),
        "statistic": float(band.scan(reading, law)[at, 0]),
        "law_without_the_peak": second,
        "gain_without_the_peak": band.log_likelihood(clean.waves[:, 0], second),
        "statistic_under_that_law": float(band.scan(reading, second)[at, 0]),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("nanograv", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    found = parallel.ordered_map(peaks, [(str(a.nanograv), name) for name in bs.OPEN], min_items=2)
    record = [one for pulsar in found for one in pulsar]
    a.out.write_text(json.dumps(record, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
