"""Forward-minus-reversed snr peak counts per distance shell near the search floor (PREDICTIONS-floor-edge-audit.md).

Usage: floor_edge_audit.py OUT.tsv (also writes counts-at-threshold.tsv beside OUT)

Reads the retained peak tables of CCD 3 (four background variants, per-shell tables) and CCD 4 stage 3 (all-node
tables), drops peaks within EXCLUDE_PX of a catalogued body's t0 pixel, counts snr peaks at or above B_s = R_s - 1 per
shell in each direction, and writes one row per table and shell plus the control statistic Z of the record.
"""

from __future__ import annotations

import csv
import gzip
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))
import parallel  # noqa: E402

EXCLUDE_PX = 5.0
BAND = 1.0
VARIANTS = ("V4", "V2k30", "V4k3", "V4k10")


def read_tsv(path: Path) -> list[dict[str, str]]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def bodies(path: Path) -> np.ndarray:
    rows = read_tsv(path)
    return np.array([[float(r["column"]), float(r["row"])] for r in rows], dtype=np.float64).reshape(-1, 2)


def keep(rows: list[dict[str, str]], known: np.ndarray, statistic: str = "snr") -> list[dict[str, str]]:
    chosen = [r for r in rows if r["statistic"] == statistic]
    if not chosen or not len(known):
        return chosen
    xy = np.array([[float(r["column"]), float(r["row"])] for r in chosen], dtype=np.float64)
    nearest = np.empty(len(xy))
    for start in range(0, len(xy), 4096):
        block = xy[start : start + 4096]
        nearest[start : start + 4096] = np.hypot(
            block[:, None, 0] - known[None, :, 0], block[:, None, 1] - known[None, :, 1]
        ).min(axis=1)
    return [r for r, gap in zip(chosen, nearest, strict=True) if gap > EXCLUDE_PX]


def row(ccd: str, table: str, shell: int, band: float, f: int, v: int, tf: int, tv: int) -> str:
    ratio = (f - v) / math.sqrt(f + v) if f + v else 0.0
    return f"{ccd}\t{table}\t{shell}\t{band:.4f}\t{f}\t{v}\t{f - v}\t{ratio:.3f}\t{tf}\t{tv}\t"


def z_of(excess: dict[int, tuple[int, int]]) -> float:
    def ratio(s: int) -> float:
        f, v = excess[s]
        return (f - v) / math.sqrt(f + v) if f + v else 0.0

    return ratio(1) - float(np.mean([ratio(s) for s in (2, 3, 4)]))


def ccd3_table(job: tuple[Path, str, np.ndarray, dict[str, float], float]) -> dict[int, tuple[int, int]]:
    """Per shell of one CCD 3 peak table: the snr peaks at or above the shell's band after the catalogue cut, and the
    cores whose smallest retained snr peak already reaches the band (the table's truncation count)."""
    d, mode, known, thresholds, offset = job
    table = read_tsv(d / f"peaks-shells-{mode}.tsv.gz")
    out = {}
    for shell in (1, 2, 3, 4):
        band = thresholds[str(shell)] - offset
        retained = [r for r in table if r["shell"] == str(shell)]
        rows = keep(retained, known)
        low: dict[str, float] = {}
        for r in retained:
            if r["statistic"] != "snr":
                continue
            low[r["core"]] = min(low.get(r["core"], math.inf), float(r["value"]))
        out[shell] = (sum(float(r["value"]) >= band for r in rows), sum(v >= band for v in low.values()))
    return out


def ccd3(evidence: Path, lines: list[str], offset: float) -> None:
    known = bodies(evidence / "blind-s19-ccd3" / "known-bodies.tsv")
    jobs = []
    for variant in VARIANTS:
        d = evidence / "blind-s19-ccd3" / variant
        thresholds = {r["shell"]: float(r["R_s"]) for r in read_tsv(d / "thresholds.tsv")}
        jobs += [(d, mode, known, thresholds, offset) for mode in ("forward", "reverse")]
    tables = parallel.ordered_map(ccd3_table, jobs, min_items=1)
    for index, variant in enumerate(VARIANTS):
        forward, reverse = tables[2 * index], tables[2 * index + 1]
        thresholds = jobs[2 * index][3]
        counts: dict[int, tuple[int, int]] = {}
        for shell in (1, 2, 3, 4):
            counts[shell] = (forward[shell][0], reverse[shell][0])
            f, v = counts[shell]
            band = thresholds[str(shell)] - offset
            lines.append(row("ccd3", variant, shell, band, f, v, forward[shell][1], reverse[shell][1]))
        lines[-1] += f"{z_of(counts):.3f}"


def ccd4_table(
    job: tuple[Path, np.ndarray, str, float],
) -> tuple[list[dict[str, str]], set[str]]:
    """One CCD 4 peak table: the rows of the statistic past the catalogue cut, less the cores whose smallest retained
    peak already reaches the band, and that set of truncated cores."""
    path, known, statistic, band = job
    all_rows = [r for r in read_tsv(path) if r["statistic"] == statistic]
    low: dict[str, float] = {}
    for r in all_rows:
        low[r["core"]] = min(low.get(r["core"], math.inf), float(r["value"]))
    truncated = {c for c, v in low.items() if v >= band}
    return [r for r in keep(all_rows, known, statistic) if r["core"] not in truncated], truncated


def ccd4(evidence: Path, lines: list[str], offset: float, stage: str, label: str) -> None:
    from blind_search_ccd import shell_of_distance

    d = evidence / stage
    summary = (d / "admit-summary.txt").read_text()
    r_all = float(summary.split("R = ", 1)[1].split()[0])
    # The summary names the statistic its R is the largest reversed peak of: snr in stage 3, robust in stage 2.
    statistic = summary.split("largest reversed ", 1)[1].split()[0]
    band = r_all - offset
    known = bodies(evidence / "blind-s19-ccd" / "known-bodies.tsv")
    counts: dict[int, tuple[int, int]] = {}
    jobs = [(d / f"peaks-{mode}.tsv.gz", known, statistic, band) for mode in ("forward", "reverse")]
    per_mode = dict(zip(("forward", "reverse"), parallel.ordered_map(ccd4_table, jobs, min_items=1), strict=True))
    cut = per_mode["forward"][1] | per_mode["reverse"][1]
    for shell in (1, 2, 3, 4):
        got = []
        for mode in ("forward", "reverse"):
            rows = [r for r in per_mode[mode][0] if r["core"] not in cut]
            got.append(
                sum(float(r["value"]) >= band and shell_of_distance(float(r["delta_au"])) + 1 == shell for r in rows)
            )
        counts[shell] = (got[0], got[1])
        f, v = counts[shell]
        lines.append(row("ccd4", label, shell, band, f, v, len(per_mode["forward"][1]), len(per_mode["reverse"][1])))
    lines[-1] += f"{z_of(counts):.3f}"


HEADER = (
    "ccd\ttable\tshell\tband\tforward\treversed\texcess\texcess_over_sigma\ttruncated_forward\ttruncated_reversed\tZ"
)


def main(out: Path) -> None:
    """Write the record's band (R_s - BAND) to OUT and the inventory's definition (at or above R_s, CCD 4 stages 2
    and 3) to counts-at-threshold.tsv beside it."""
    lines = [HEADER]
    ccd3(HERE, lines, BAND)
    ccd4(HERE, lines, BAND, "blind-s19-ccd-stage3", "stage3")
    out.write_text("\n".join(lines) + "\n")
    at = [HEADER]
    ccd3(HERE, at, 0.0)
    ccd4(HERE, at, 0.0, "blind-s19-ccd", "stage2")
    ccd4(HERE, at, 0.0, "blind-s19-ccd-stage3", "stage3")
    out.with_name("counts-at-threshold.tsv").write_text("\n".join(at) + "\n")
    print("\n".join(lines + at[1:]))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
