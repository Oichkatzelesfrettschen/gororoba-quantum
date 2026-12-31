"""How the difference of SORCE and TSIS-1 depends on the pairing, the trend and the time. Exploratory.

overlap_follow_up.py SORCE TSIS --out FILE
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from series_controls import OVERLAP

from gororoba_quantum.spectra import series

MAY_2018 = 2458239.5


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sorce", type=Path)
    parser.add_argument("tsis", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    sorce, tsis = series.load_sorce(a.sorce).between(OVERLAP, np.inf), series.load_tsis(a.tsis)
    _, i, j = np.intersect1d(np.round(sorce.days), np.round(tsis.days), return_indices=True)
    days, apart = sorce.days[i], np.abs(sorce.days[i] - tsis.days[j])
    pair = sorce.values[i], tsis.values[j]

    def read(keep: np.ndarray, degree: int) -> dict[str, float]:
        x = days[keep] - days[keep].mean()
        rest = [v[keep] - np.polyval(np.polyfit(x, v[keep], degree), x) for v in pair]
        scatter, difference = float(rest[0].std()), float((rest[0] - rest[1]).std())
        return {"days": int(keep.sum()), "scatter": scatter, "difference": difference, "ratio": difference / scatter}

    every = np.ones(len(days), bool)
    record = {
        "trend_degree": {str(d): read(every, d) for d in range(4)},
        "pairs_within_0.05_day": read(apart <= 0.05, 2),
        "before_may_2018": read(days < MAY_2018, 2),
        "from_may_2018": read(days >= MAY_2018, 2),
    }
    a.out.write_text(json.dumps(record, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
