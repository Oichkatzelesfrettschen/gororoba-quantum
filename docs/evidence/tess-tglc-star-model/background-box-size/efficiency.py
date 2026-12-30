"""A logistic in magnitude for the share of injected bodies the search finds, on each CCD (sector 19).

Usage: python efficiency.py [--check]

Survey simulators read a detection efficiency as 1 / (1 + exp((m - m50) / w)). The counts are the `listed` column of
completeness.tsv at 15 by 15 pixels, 16 injections for each of four fluxes at each of four distances. m50 and w are
those of largest likelihood, their errors come from its second derivatives, and the deviance of the 16 cells about
the fit, on 14 degrees of freedom, says whether magnitude alone describes them. The record is PREDICTION-efficiency.md.

The magnitude is that of the injected flux in the TESS band, 20.44 for 1 e/s (TESS Instrument Handbook), with the flux
unit of the lattice, 0.91 e/s. No V scale is given: 0.91 e/s is what the search measured for 2010 WD81, and copies of a
body come back with 0.66 to 0.90 of their injected flux, so the V of that body does not belong to an injected 0.91 e/s.
Writes efficiency.tsv beside this file.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FOLDERS = {"camera 1 CCD 3": "tables", "camera 1 CCD 4": "tables-ccd4", "camera 3 CCD 2": "tables-cam3-ccd2"}
UNIT, BAND_ZERO = 0.91, 20.44
LIMIT = 29.141  # chi-square of 14 degrees of freedom at 1 percent


def share(fit: np.ndarray, m: np.ndarray) -> np.ndarray:
    """Share found at a magnitude; fit holds the logit at magnitude 0 and its fall a magnitude."""
    return np.asarray(1.0 / (1.0 + np.exp(-(fit[0] - fit[1] * m))))


def logistic(m: np.ndarray, found: np.ndarray, tried: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The logistic of largest likelihood and the covariance of its two terms, by Newton steps."""
    rows, fit = np.stack([np.ones_like(m), -m], 1), np.zeros(2)
    for _ in range(50):
        p = share(fit, m)
        bend = (rows * (tried * p * (1 - p))[:, None]).T @ rows
        step = np.linalg.solve(bend, rows.T @ (found - tried * p))
        fit = fit + step
        if np.abs(step).max() < 1e-12:
            return fit, np.linalg.inv(bend)
    raise ValueError("the counts hold no finite logistic")


def deviance(found: np.ndarray, tried: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Twice the log likelihood each cell loses to the fit."""
    lost = tried - found
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(found > 0, found * np.log(found / (tried * p)), 0.0)
        b = np.where(lost > 0, lost * np.log(lost / (tried * (1 - p))), 0.0)
    return np.asarray(2 * (a + b))


def cells(folder: str) -> np.ndarray:
    """Factor, distance, tried and found of the 16 cells at 15 pixels."""
    with (HERE / folder / "completeness.tsv").open() as handle:
        rows = [r for r in csv.DictReader(handle, delimiter="\t") if r["box_px"] == "15"]
    keys = ("factor_of_0.91_e_s", "delta_au", "injections", "listed")
    out = np.array([[float(r[k]) for k in keys] for r in rows if "all" not in (r[keys[0]], r[keys[1]])])
    if out.shape != (16, 4):
        raise ValueError(f"{folder}: {out.shape} is not the lattice of 16 cells")
    return out


def table() -> str:
    head = [
        "field",
        "tried",
        "found",
        "m50_band",
        "m50_error",
        "width",
        "width_error",
        "deviance_14",
        "one_magnitude_law",
        "largest_cell_residual",
    ]
    distances = [33, 45, 60, 80]
    lines = ["\t".join(head + [f"found_less_fit_{d}_au" for d in distances])]
    for field, folder in FOLDERS.items():
        f, d, tried, found = cells(folder).T
        m = -2.5 * np.log10(f)
        fit, cov = logistic(m, found, tried)
        p = share(fit, m)
        middle, width = fit[0] / fit[1], 1 / fit[1]
        slope = np.array([1 / fit[1], -fit[0] / fit[1] ** 2])
        unit = BAND_ZERO - 2.5 * np.log10(UNIT)
        total = deviance(found, tried, p).sum()
        values = [middle + unit, np.sqrt(slope @ cov @ slope), width, np.sqrt(cov[1, 1]) / fit[1] ** 2]
        text = [field, f"{tried.sum():.0f}", f"{found.sum():.0f}", *(f"{v:.3f}" for v in values), f"{total:.1f}"]
        left = found - tried * p
        text += ["yes" if total < LIMIT else "no", f"{left[np.abs(left).argmax()]:+.1f}"]
        # The fit's first equation sets the summed residual to zero and the fitted share depends on flux alone, so
        # the residual of a distance is its count less a quarter of the total: two decimals hold it exactly.
        text += [f"{left[d == x].sum():+.2f}" for x in distances]
        lines.append("\t".join(text))
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if argv not in ([], ["--check"]):
        raise SystemExit(__doc__)
    text, path = table(), HERE / "efficiency.tsv"
    if argv:
        same = path.read_text() == text
        print("the retained table" if same else "NOT the retained table")
        return int(not same)
    path.write_text(text)
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
