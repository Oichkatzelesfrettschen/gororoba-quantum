"""Power and position error of each season from the retained cells, and the tests of the prediction once opened.

read_cells.py NULL_CELLS INJECT_CELLS [TIE]
"""

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import blind_s19_ccd4_astrometry as a  # noqa: E402

FRAMES = 0.15  # arcsec, the agreement of the two surveys' frames
PLACES = Path(__file__).with_name("places.tsv")


def rows(path):
    with Path(path).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main(null_path, inject_path, tie_path=None):
    null, inject = rows(null_path), rows(inject_path)
    epochs = {r["season"]: float(r["epoch_btjd"]) for r in rows(PLACES)}
    tie = {}
    if tie_path:
        text = Path(tie_path).read_text().splitlines()
        first = next(i for i, line in enumerate(text) if line.startswith("season"))
        tie = {q[0]: np.array(q[1:], float) for q in (line.split("\t") for line in text[first + 1 :])}
    total = {"zero": 0.0, "tie": 0.0} if tie else {}
    flux, weight = 0.0, 0.0
    for year in a.YEARS:
        bar = max(float(r["S"]) for r in null if r["season"] == year and r["kind"] == "null")
        mine = [r for r in inject if r["season"] == year]
        good = [r for r in mine if float(r["S"]) > bar]
        miss = np.array([[float(r["x"]) - float(r["body_x"]), float(r["y"]) - float(r["body_y"])] for r in good])
        error, bias = np.sqrt((miss**2).mean(0)), miss.mean(0)
        middle = float(np.median([float(r["S"]) for r in good]))
        gain = np.median([float(r["flux"]) for r in good]) / 10 ** (-0.4 * (a.MAGNITUDE - 22.5))
        print(f"{year}: bar {bar:.2f}, recovered {len(good)} of {len(mine)}, median S {middle:.2f},", end=" ")
        print(f"error {error[0]:.2f} by {error[1]:.2f} arcsec, mean miss {bias[0]:.2f} {bias[1]:.2f}, flux {gain:.2f}")
        home = next((r for r in null if r["season"] == year and r["kind"] == "home"), None)
        if home is None:
            continue
        s, place = float(home["S"]), np.array([float(home["x"]), float(home["y"])])
        error = error * middle / s
        _, cov = a.spread_of_places(epochs[year])
        chi = [place @ np.linalg.solve(cov + np.diag(error**2), place)]
        against = ""
        if tie:
            off, spread = tie[year][:2], tie[year][2]
            for name, gap in (("zero", place), ("tie", place - off)):
                total[name] += float((gap**2 / (error**2 + spread**2 + FRAMES**2)).sum())
            against = f" from the Pan-STARRS1 place {place[0] - off[0]:.2f} {place[1] - off[1]:.2f},"
        value = float(home["flux"]) / gain
        flux, weight = flux + value * s**2 / value**2, weight + s**2 / value**2
        print(
            f"  home S {s:.2f}, place {place[0]:.2f} {place[1]:.2f} +- {error[0]:.2f} {error[1]:.2f}, G-3 chi-square"
            f" {chi[0]:.2f},{against}"
            f" r {22.5 - 2.5 * np.log10(value):.2f} +- {1.0857 / s:.2f}"
        )
        total["G-3"] = total.get("G-3", 0.0) + float(chi[0])
    if "G-3" in total:
        print("sums:", ", ".join(f"{k} {v:.1f}" for k, v in total.items()), "on 10 degrees of freedom")
        print(f"weighted mean r {22.5 - 2.5 * np.log10(flux / weight):.2f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
