"""Explore the historical Gumbel extrapolation at 5 percent. These fits cannot certify a search."""

import argparse
import math
from pathlib import Path

import background_box_size as bbs
import completeness

from tess.selection import recovery_by_cell


def sensitivity(folder: Path, *, cells=False):
    for size in (5, 7, 9, 11, 15):
        path = folder / f"injections-grid7-b{size}.tsv"
        if not path.is_file():
            continue
        scores = bbs.scores(bbs.read(path))
        rows = bbs.read(folder / f"reverse-core-maxima-b{size}.tsv")
        if len(rows) != 64 or len({r["core"] for r in rows}) != 64 or len(scores) != 256:
            raise ValueError("incomplete historical grid")
        maximum = [float(r["value"]) for r in rows]
        location, scale = bbs.gumbel_fit(maximum)
        limit = location + scale * math.log(len(maximum) / -math.log1p(-0.05))
        old = bbs.above(scores, completeness.median_threshold(maximum))
        new = bbs.above(scores, limit)
        prefix = (folder.name, size, f"{limit:.4f}")
        if cells:
            rows_by_site = ((key[2:], key[:2], key in new) for key in scores)
            groups = sorted(recovery_by_cell(rows_by_site))
            if len(groups) != 16 or any(group[1] != 16 for group in groups):
                raise ValueError("invalid historical flux-distance grid")
            for (factor, distance), n, k, fraction, low, high in groups:
                yield (*prefix, factor, distance, n, k, f"{fraction:.4f}", f"{low:.4f}", f"{high:.4f}")
        else:
            yield (*prefix, len(old), len(new))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cells", action="store_true", help="show conditional counts at the single-size model threshold"
    )
    args = parser.parse_args()
    columns = (
        ["factor", "distance_au", "n", "listed", "fraction", "wilson_low", "wilson_high"]
        if args.cells
        else ["listed_median", "listed_95"]
    )
    print("table", "width", "model_95", *columns, sep="\t")
    for name in ("tables", "tables-ccd4", "tables-cam3-ccd2"):
        for row in sensitivity(Path(__file__).resolve().parent / name, cells=args.cells):
            print(*row, sep="\t")
