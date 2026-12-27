"""The flux of a forced read in six segments of the sector (PREDICTION.md, fourth read).

Usage: python segment_split.py table TABLES [--check]

forced-tracks.tsv of a table folder of ../background-box-size holds, for each faint injection of a CCD and each
box size, a read on the injected track at the injected pixel (kind injected) and one on the same track at an empty
pixel (kind displaced), each with the flux and its error in the six segments of the sector. The statistic of a
read is X' = Σ w_k (f_k - m)² / s², with w_k = e_k^-2, m the weighted mean of the six fluxes and s the null scale
of the read: under independent Gaussian noise it follows chi-square with five degrees of freedom at a source and
at an empty place alike. The published rule keeps a read when Σ (f_k - m)² / ((s e_k)² + (SCATTER m)²) is under
RULE a degree of freedom and the read keeps KEEP of its S/N without its strongest segment. table writes
TABLES/segment-split.tsv, one row a CCD, box size and kind; --check compares it with the recomputation. The
script takes no random input.
"""

from __future__ import annotations

import math
import statistics
import sys
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import orbit_contrast as oc  # noqa: E402

BOX = HERE.parent / "background-box-size"
FOLDERS = {"cam1-ccd3": "tables", "cam1-ccd4": "tables-ccd4", "cam3-ccd2": "tables-cam3-ccd2"}
SEGMENTS = 6
# The 95 percent point of chi-square with five degrees of freedom.
CHI95 = 11.07
SCATTER = 0.30
RULE = 2.5
KEEP = 0.60
LIKE = 5.0
TOLERANCE = 1e-4
COLUMNS = (
    "ccd",
    "box_px",
    "kind",
    "reads",
    "six_segments",
    "mean_x",
    "median_x",
    "share_above_11.07",
    "ks_against_displaced",
    "ks_p",
    "mean_less_displaced",
    "reads_snr_5",
    "kept_by_rule",
    "largest_recombination_gap",
)


class Split(NamedTuple):
    x: float
    kept: bool
    gap: float


def split(row: dict[str, str]) -> Split | None:
    """X', the verdict of the published rule and the recombination gap of a read; None where a segment has no
    weight."""
    flux = [float(row[f"flux_{k}"]) for k in range(1, SEGMENTS + 1)]
    error = [float(row[f"error_{k}"]) for k in range(1, SEGMENTS + 1)]
    if not all(math.isfinite(v) for v in (*flux, *error)):
        return None
    weight = [e**-2 for e in error]
    total = sum(weight)
    mean = sum(w * f for w, f in zip(weight, flux, strict=True)) / total
    scale = float(row["null_scale"])
    x = sum(w * (f - mean) ** 2 for w, f in zip(weight, flux, strict=True)) / scale**2
    widened = sum(
        (f - mean) ** 2 / ((scale * e) ** 2 + (SCATTER * mean) ** 2) for f, e in zip(flux, error, strict=True)
    )
    strongest = max(range(SEGMENTS), key=lambda k: flux[k] / error[k])
    rest = [k for k in range(SEGMENTS) if k != strongest]
    whole = sum(w * f for w, f in zip(weight, flux, strict=True)) / math.sqrt(total)
    without = sum(weight[k] * flux[k] for k in rest) / math.sqrt(sum(weight[k] for k in rest))
    kept = widened / (SEGMENTS - 1) < RULE and whole > 0.0 and without >= KEEP * whole
    whole_error = float(row["flux_error"])
    gap = max(abs(mean - float(row["flux"])), abs(total**-0.5 - whole_error)) / whole_error
    return Split(x, kept, gap)


def summary(name: str, rows: oc.Rows) -> list[tuple[str, ...]]:
    """The rows of one CCD: by box size, the displaced reads and then the injected reads against them."""
    lines: list[tuple[str, ...]] = []
    for size in sorted({int(r["box_px"]) for r in rows}, reverse=True):
        empty: list[float] = []
        for kind in ("displaced", "injected"):
            members = [r for r in rows if int(r["box_px"]) == size and r["kind"] == kind]
            pairs = [(r, s) for r in members if (s := split(r)) is not None]
            if not pairs:
                raise SystemExit(f"{name}: no {kind} read with six segments at {size} px")
            xs = [s.x for _, s in pairs]
            bright = [s for r, s in pairs if float(r["snr"]) >= LIKE]
            if kind == "displaced":
                empty = xs
                against = ("-", "-", "-")
            else:
                d, p = oc.kolmogorov_smirnov(xs, empty)
                against = (f"{d:.3f}", f"{p:.3f}", f"{statistics.fmean(xs) - statistics.fmean(empty):+.3f}")
            cells = (
                name,
                str(size),
                kind,
                str(len(members)),
                str(len(pairs)),
                f"{statistics.fmean(xs):.3f}",
                f"{statistics.median(xs):.3f}",
                f"{sum(x > CHI95 for x in xs) / len(xs):.3f}",
                *against,
                str(len(bright)),
                str(sum(s.kept for s in bright)),
                f"{max(s.gap for _, s in pairs):.1e}",
            )
            lines.append(cells)
    return lines


def table(box: Path = BOX) -> str:
    lines = ["\t".join(COLUMNS)]
    for name, folder in FOLDERS.items():
        lines.extend("\t".join(cells) for cells in summary(name, oc.read(box / folder / "forced-tracks.tsv")))
    return "\n".join(lines) + "\n"


def main() -> None:
    args = sys.argv[1:]
    if args[:1] == ["table"] and len(args) in (2, 3) and args[2:] in ([], ["--check"]):
        path, text = Path(args[1]) / "segment-split.tsv", table()
        if len(args) == 2:
            path.write_text(text)
        elif path.read_text() != text:
            raise SystemExit("segment-split.tsv differs from its recomputation")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
