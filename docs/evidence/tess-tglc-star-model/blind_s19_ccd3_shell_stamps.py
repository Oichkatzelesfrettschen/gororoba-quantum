#!/usr/bin/env python3
"""Shape stamps of the CCD 3 V4 shell 1 forward peaks at or above R_1 (PREDICTIONS-in-grid-forced-scores.md, Shell 1
stamps).

Usage (from this directory): python blind_s19_ccd3_shell_stamps.py BINNED OUT DEST, with BINNED and OUT the CCD 3 binned
and stage 2 trees of blind_search_ccd.py. Each snr row of blind-s19-ccd3/V4/peaks-shells-forward.tsv.gz in shell 1 at
or above that shell's R_s, more than EXCLUDE_PX from every slow-table body's t0 pixel, is stamped on its trial track in
the forward cube by run_task of blind_s19_ccd3_shape.py; DEST receives stamps.tsv and summary.txt. The probe takes no
random input.
"""

from __future__ import annotations

import csv
import gzip
import math
import sys
from pathlib import Path
from typing import Any

import blind_s19_ccd3_shape as sh

VARIANT = "V4"
SHELL = "1"
EXCLUDE_PX = 5.0


def peak_tasks(binned: Path, out: Path, here: Path) -> list[tuple[Any, ...]]:
    """One forward task per core holding a qualifying shell 1 row, each row a candidate track of the shape step."""
    d = here / "blind-s19-ccd3" / VARIANT
    with (d / "thresholds.tsv").open() as f:
        limit = {r["shell"]: float(r["R_s"]) for r in csv.DictReader(f, delimiter="\t")}[SHELL]
    with (here / "blind-s19-ccd3" / "known-bodies.tsv").open() as f:
        known = [(float(r["column"]), float(r["row"])) for r in csv.DictReader(f, delimiter="\t")]
    by_core: dict[tuple[int, int], list[tuple[Any, ...]]] = {}
    with gzip.open(d / "peaks-shells-forward.tsv.gz", "rt") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["shell"] != SHELL or r["statistic"] != "snr" or float(r["value"]) < limit:
                continue
            x, y = float(r["column"]), float(r["row"])
            if any(math.hypot(x - kx, y - ky) <= EXCLUDE_PX for kx, ky in known):
                continue
            i, j = (int(v) for v in r["core"].split(","))
            by_core.setdefault((i, j), []).append(
                (
                    "candidate",
                    int(r["column"]),
                    int(r["row"]),
                    float(r["delta_au"]),
                    float(r["v_east_au_day"]),
                    float(r["v_north_au_day"]),
                    float(r["value"]),
                    0.0,
                    False,
                )
            )
    return [(str(binned), str(out), VARIANT, "forward", i, j, v) for (i, j), v in sorted(by_core.items())]


def main() -> None:
    args = sys.argv[1:]
    if len(args) != 3:
        raise SystemExit(__doc__)
    binned, out, dest = (Path(a) for a in args)
    sh.b.set_ccd(3)
    sh.b.check_field(binned)
    work = peak_tasks(binned, out, sh.HERE)
    results = sh.parallel.ordered_map(sh.run_task, work, min_items=1)
    rows: list[tuple[Any, ...]] = []
    for part, _seconds, _rss in results:
        rows += part
    rows.sort(key=lambda r: (r[1], r[3], r[4]))
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "stamps.tsv").write_text(sh.HEADER + "".join("\t".join(sh.shp.fmt(v) for v in r) + "\n" for r in rows))
    col = {name: k for k, name in enumerate(sh.HEADER.split())}
    lines = [
        f"{r[col['core']]} ({r[col['column']]}, {r[col['row']]}) {r[col['distance_au']]} au"
        f" score {r[col['peak_score']]}:"
        f" sigma {r[col['sigma']]:.4f}, epsf_chi2 {r[col['epsf_chi2']]:.3f}, offset {r[col['centroid_offset']]:.3f},"
        f" null-like {r[col['sigma']] > sh.NULL_LIKE_SIGMA}"
        for r in rows
    ]
    (dest / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
