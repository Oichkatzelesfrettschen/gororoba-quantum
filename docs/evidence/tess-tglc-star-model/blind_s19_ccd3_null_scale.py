#!/usr/bin/env python3
"""Stability of the stage 3 empirical null at the CCD 3 core 5,7 peak (PREDICTIONS-blind-s19-ccd3-null-scale.md).

Usage (from this directory):
  python blind_s19_ccd3_null_scale.py BINNED OUT DEST

For each point of POINTS, search_core of blind_search_ccd.py builds the core's V4 cube, trial tracks and GPU stack as
the search did. In place of the search it evaluates empirical_null at the point's pixel for the registered draw (24
tracks, the CCD 3 null seed), five further draws of 24 tracks and one draw of 200 tracks, seeded from DRAWS.
null-scale.tsv records each draw's null mean, null scale and the snr the point's registered robust score gives under
it.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import blind_s19_ccd3_shape as shape3
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parents[2] / "gororoba_quantum"))

import qrng_seeds  # noqa: E402

b = shape3.b
VARIANT = "V4"
LEDGER = "qrng:docs/evidence/anu_qrng/draw-2026-12-21T032937Z.json"
FRESH = "qrng:docs/evidence/anu_qrng/draw-2026-12-21T200802Z.json"
# (core i, core j, cube, one-based raw column, row, registered robust, registered snr)
POINTS = (
    (5, 7, "forward", 1433, 1998, 10.0007, 7.6567),
    (5, 7, "reverse", 1557, 1995, 7.4337, 5.8787),
    (0, 4, "reverse", 196, 1158, 10.6273, 7.1667),
    (6, 5, "reverse", 1758, 1428, 9.7334, 6.9119),
    (5, 2, "reverse", 1496, 640, 9.0889, 6.7177),
)
# (label, track count, seed reference); None is the search's registered CCD 3 seed.
DRAWS = (
    ("registered", 24, None),
    *((f"draw{k}", 24, f"{LEDGER}#{k}") for k in range(11, 16)),
    ("count200", 200, f"{FRESH}#0"),
)
HEADER = "core\tcube\tcolumn\trow\tdraw\tcount\tseed_ref\tseed\tnull_mean\tnull_scale\trobust\tsnr\n"


class Evaluated(Exception):
    """Carries the null of every draw out of search_core once the stack exists."""

    def __init__(self, rows: list[tuple[Any, ...]]) -> None:
        super().__init__("evaluated")
        self.rows = rows


def window_index(binned: Path, i: int, j: int, column: int, row: int) -> tuple[int, int]:
    """(y, x) of a one-based raw pixel in the maps search_core builds over core i, j."""
    record = json.loads((binned / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    cx0, cy0, *_ = b.core_geometry(i, j, c1 - c0 + 1, r1 - r0 + 1)
    y, x = row - r0 - cy0, column - c0 - cx0
    if not (0 <= y < b.CORE and 0 <= x < b.CORE):
        raise SystemExit(f"({column}, {row}) lies outside core {i},{j}")
    return y, x


def evaluate(binned: Path, out: Path, point: tuple[Any, ...]) -> list[tuple[Any, ...]]:
    i, j, cube, column, row, robust, _ = point
    y, x = window_index(binned, i, j, column, row)
    original_null, original_search = b.empirical_null, b.fused_search

    def skip_search(gpu, shifts, window, *args, **kwargs):
        shape = (window[1] - window[0], window[3] - window[2])
        return {"orbit1": np.zeros(shape), "orbit2": np.zeros(shape), "robust": np.zeros(shape)}

    def nulls(gpu, shifts, window, kappa, min_cover, count=24, radius=50, seed=None):
        if seed != b.CCD3_NULL_TRACK_SEED:
            raise SystemExit(f"search_core passed seed {seed}, not the CCD 3 seed")
        rows = []
        for label, count, ref in DRAWS:
            value = seed if ref is None else qrng_seeds.resolve(ref)[0]
            mean, scale = original_null(gpu, shifts, window, kappa, min_cover, count=count, seed=value)
            m, s = float(mean[y, x]), float(scale[y, x])
            rows.append(
                (
                    f"{i},{j}",
                    cube,
                    column,
                    row,
                    label,
                    count,
                    ref or "registered",
                    value,
                    m,
                    s,
                    robust,
                    (robust - m) / s,
                )
            )
        raise Evaluated(rows)

    b.empirical_null, b.fused_search = nulls, skip_search
    try:
        b.search_core(binned, out, cube, i, j, detector="stage3", variant=VARIANT)
    except Evaluated as done:
        return done.rows
    finally:
        b.empirical_null, b.fused_search = original_null, original_search
    raise SystemExit(f"search_core returned without evaluating the null at {point}")


def fmt(value: Any) -> str:
    return f"{value:.6g}" if isinstance(value, float) else str(value)


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    binned, out, dest = (Path(a) for a in sys.argv[1:])
    b.set_ccd(3)
    b.ENGINE = "fused"
    rows = []
    for point in POINTS:
        part = evaluate(binned, out, point)
        registered = next(r for r in part if r[4] == "registered")
        print(
            f"{point[0]},{point[1]} {point[2]}: registered snr {registered[-1]:.4f} (recorded {point[6]:.4f})",
            file=sys.stderr,
        )
        rows += part
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "null-scale.tsv").write_text(HEADER + "".join("\t".join(fmt(v) for v in r) + "\n" for r in rows))


if __name__ == "__main__":
    main()
