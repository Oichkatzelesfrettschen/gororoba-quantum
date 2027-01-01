"""Scan the published residuals of the 46 pulsars of the period sets with nothing planted. Exploratory.

    published_peaks.py RELEASE [--out FILE]

For each pulsar: the highest statistic, its period, and the share of 1,000 noise draws from the release's own noise
model whose highest statistic reaches it.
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
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402
from spectra import timing  # noqa: E402

DRAWS, BLOCK = 1000, 250
SEED = 21665
FLOOR = 1e-6


def peak(item: tuple[int, str, str]) -> dict[str, Any]:
    index, par, tim = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    data = timing.from_pint(*timing.load(Path(par), Path(tim)))
    marginal, grid = timing.Marginal(data), timing.frequency_grid(data.days)
    scan, rng = timing.Scan(marginal, grid, floor=FLOOR), np.random.default_rng([SEED, index])
    found = scan(data.residual[:, None])[0][:, 0]
    best = int(np.nanargmax(found))
    noise = np.concatenate([np.nanmax(scan(marginal.noise(rng, BLOCK))[0], axis=0) for _ in range(DRAWS // BLOCK)])
    return {
        "pulsar": Path(par).name.split("_")[0],
        "peak": float(found[best]),
        "period_days": float(1 / grid[best]),
        "p": float((1 + (noise >= found[best]).sum()) / (1 + DRAWS)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("release", type=Path)
    parser.add_argument("--out", type=Path, default=HERE / "published-peaks.json")
    a = parser.parse_args()
    names = [list(r["sha256"]) for r in json.loads((HERE / "period-sets-fresh.json").read_text())["pulsars"]]
    items = [
        (
            i,
            *(
                str(next((a.release / "narrowband" / kind).glob(n)))
                for kind, n in zip(("par", "tim"), sorted(pair), strict=True)
            ),
        )
        for i, pair in enumerate(names)
    ]
    rows = sorted(ordered_map(peak, items), key=lambda r: (r["p"], -r["peak"]))
    a.out.write_text(json.dumps({"set": "fresh", "draws": DRAWS, "pulsars": rows}, indent=1, allow_nan=False) + "\n")
    for r in rows[:12]:
        print(r)


if __name__ == "__main__":
    main()
