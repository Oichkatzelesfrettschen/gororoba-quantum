"""What a fit of the red noise leaves of the two periods of J1022+1001, planted in its EPTA arrivals.

    refit_j1022.py EPTA --out FILE

The release gives red noise at 30 frequencies. Its law is fitted here at those frequencies to the residuals with the
signal in place, and the statistic is read under the law before and after.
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

from spectra import band_noise, epta, timing  # noqa: E402

MODES, PHASES = 30, 8
# Period (d) and amplitude (s) in NANOGrav: docs/evidence/spectra-epta-arrivals/j1022.json.
PLANTED = ((196.2, 1.991e-6), (30.875, 2.374e-6))


def statistic(band: band_noise.BandNoise, wave: np.ndarray, residual: np.ndarray, law: tuple[float, float]) -> float:
    both = np.column_stack([wave, residual])
    gram = band.gram(both, law)
    return float(gram[2, :2] @ np.linalg.solve(gram[:2, :2], gram[:2, 2]))


def measure(release: Path) -> dict[str, Any]:
    data = epta.arrivals(release, bs.READ, "DR2new", leave_out=("red",))
    band = band_noise.BandNoise(data, shortest=float(np.ptp(data.days)) / (MODES + 0.5))
    given = json.loads((release / "noisefiles/DR2new" / f"{bs.READ}_noise.json").read_text())
    (amplitude,) = (v for k, v in given.items() if k.endswith("_rn_log10_A"))
    (slope,) = (v for k, v in given.items() if k.endswith("_rn_gamma"))
    law = (float(amplitude), float(slope))
    out: dict[str, Any] = {"modes": len(band.frequencies), "law_of_the_release": law, "planted": []}
    for period, size in PLANTED:
        wave = timing.quadratures(data.days, 1 / period)
        rows = []  # Eight phases take 0.07 s on one core, less than a pool needs to start.
        for phase in np.arange(PHASES) * 2 * np.pi / PHASES:
            residual = data.residual + size * wave @ [np.cos(phase), np.sin(phase)]
            fitted = band.fit(band.read(residual[:, None]).waves[:, 0])
            rows.append((statistic(band, wave, residual, law), statistic(band, wave, residual, fitted), *fitted))
        before, after, amplitudes, slopes = np.array(rows).T
        out["planted"].append(
            {
                "period_days": period,
                "amplitude_us": 1e6 * size,
                "before": [float(before.min()), float(before.max())],
                "after": [float(after.min()), float(after.max())],
                "median_law": [float(np.median(amplitudes)), float(np.median(slopes))],
            }
        )
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("epta", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    a.out.write_text(json.dumps(measure(a.epta), indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
