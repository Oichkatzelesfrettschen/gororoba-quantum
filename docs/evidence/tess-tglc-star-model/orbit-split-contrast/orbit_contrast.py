"""The orbit contrast of blind-search peaks: the combination of the two per-orbit scores that a constant source
leaves at zero.

Usage, with ADMIT an admit3 output folder (peaks-forward.tsv.gz, peaks-reverse.tsv.gz, peaks-grid7.tsv.gz and
injections-grid7.tsv) outside the checkout and TABLES the tables directory beside this file:
  python orbit_contrast.py extract ADMIT TABLES NAME   the snr rows of FLOOR or more -> TABLES/peaks-NAME.tsv
  python orbit_contrast.py table TABLES [--check]      TABLES/contrast.tsv from every TABLES/peaks-*.tsv

With o_1 and o_2 the orbit scores, s the weight share of orbit 1 and r the robust score, r = sqrt(s) o_1 +
sqrt(1 - s) o_2 and the contrast is c = sqrt(1 - s) o_1 - sqrt(s) o_2. PREDICTION.md derives why c carries no
information about a constant source under Gaussian bins and fixes what is read; RESULT.md gives the unit of c, the
robust score over the snr of a row, which the scaled columns divide by. The script takes no random input.
"""

from __future__ import annotations

import csv
import gzip
import math
import statistics
import sys
from pathlib import Path

FLOOR = 5.5
FAR_AU = 77.8
NEAR_IN = 2.0
CUT = 2.5
IDENTITY_BOUND = 0.002
PEAK_COLUMNS = ("pass", "core", "snr", "column", "row", "delta_au", "robust", "orbit1", "orbit2", "share1")
CONTRAST_COLUMNS = (
    "ccd",
    "set",
    "peaks",
    "mean",
    "sd",
    "share_over_cut",
    "top_snr",
    "top_contrast",
    "ks_d_against_reverse",
    "ks_p_against_reverse",
    "null_scale",
    "scaled_mean",
    "scaled_sd",
    "scaled_share_over_cut",
    "ks_d_sector_frame",
    "ks_p_sector_frame",
)
Rows = list[dict[str, str]]


def read(path: Path) -> Rows:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def contrast(row: dict[str, str]) -> float:
    share = float(row["share1"])
    return math.sqrt(1.0 - share) * float(row["orbit1"]) - math.sqrt(share) * float(row["orbit2"])


def null_scale(row: dict[str, str]) -> float:
    """The robust score over the snr of a row: the spread the engine's reversed null gives the robust score of that
    track, and so the unit of the contrast."""
    return float(row["robust"]) / float(row["snr"])


def identity_gap(row: dict[str, str]) -> float:
    share = float(row["share1"])
    rebuilt = math.sqrt(share) * float(row["orbit1"]) + math.sqrt(1.0 - share) * float(row["orbit2"])
    return abs(rebuilt - float(row["robust"]))


def extract(admit: Path) -> str:
    """The rows of peaks-NAME.tsv: the reversed and forward snr rows of FLOOR or more, and for each injection the
    largest grid7 snr row within NEAR_IN px of its place where that row reaches FLOOR. A folder without a grid7 pass
    gives no injection row. The grid7 rows are indexed by cells of NEAR_IN px, so each place reads nine cells."""
    lines = ["\t".join(PEAK_COLUMNS)]

    def cells_of(name: str, r: dict[str, str]) -> str:
        return "\t".join(
            (
                name,
                r["core"],
                r["value"],
                r["column"],
                r["row"],
                r["delta_au"],
                r["other"],
                r["orbit1"],
                r["orbit2"],
                r["share1"],
            )
        )

    passes = {
        mode: [r for r in read(admit / f"peaks-{mode}.tsv.gz") if r["statistic"] == "snr"]
        for mode in ("reverse", "forward", "grid7")
        if mode != "grid7" or (admit / "peaks-grid7.tsv.gz").exists()
    }
    for mode in ("reverse", "forward"):
        lines += [cells_of(mode, r) for r in passes[mode] if float(r["value"]) >= FLOOR]
    cells: dict[tuple[int, int], Rows] = {}
    for r in passes.get("grid7", []):
        cells.setdefault((int(float(r["column"]) // NEAR_IN), int(float(r["row"]) // NEAR_IN)), []).append(r)
    for place in read(admit / "injections-grid7.tsv") if "grid7" in passes else []:
        column, row = float(place["column"]), float(place["row"])
        i, j = int(column // NEAR_IN), int(row // NEAR_IN)
        near = [
            r
            for a in (i - 1, i, i + 1)
            for b in (j - 1, j, j + 1)
            for r in cells.get((a, b), [])
            if math.hypot(float(r["column"]) - column, float(r["row"]) - row) <= NEAR_IN
        ]
        best = max(near, key=lambda r: float(r["value"]), default=None)
        if best is not None and float(best["value"]) >= FLOOR:
            lines.append(cells_of("injection", best))
    return "\n".join(lines) + "\n"


def kolmogorov_smirnov(a: list[float], b: list[float]) -> tuple[float, float]:
    """The two-sample statistic D and its asymptotic two-sided p."""
    a, b = sorted(a), sorted(b)
    i = j = 0
    d = 0.0
    while i < len(a) and j < len(b):
        x = min(a[i], b[j])
        while i < len(a) and a[i] <= x:
            i += 1
        while j < len(b) and b[j] <= x:
            j += 1
        d = max(d, abs(i / len(a) - j / len(b)))
    root = math.sqrt(len(a) * len(b) / (len(a) + len(b)))
    lam = (root + 0.12 + 0.11 / root) * d
    # The alternating series converges for lam away from zero; below 0.3 the value is 1 to nine decimals.
    if lam < 0.3:
        return d, 1.0
    p = 2.0 * sum((-1.0) ** (k - 1) * math.exp(-2.0 * k * k * lam * lam) for k in range(1, 101))
    return d, min(1.0, max(0.0, p))


def sets_of(rows: Rows) -> dict[str, Rows]:
    reverse = [r for r in rows if r["pass"] == "reverse"]
    return {
        "reverse": reverse,
        "reverse far": [r for r in reverse if float(r["delta_au"]) >= FAR_AU],
        "forward": [r for r in rows if r["pass"] == "forward"],
        "injection": [r for r in rows if r["pass"] == "injection"],
    }


def table(folder: Path) -> str:
    lines = ["\t".join(CONTRAST_COLUMNS)]
    for path in sorted(folder.glob("peaks-*.tsv")):
        rows = read(path)
        worst = max(identity_gap(r) for r in rows)
        if worst > IDENTITY_BOUND:
            raise SystemExit(f"{path.name}: the robust score differs from its orbit parts by {worst:.4f}")
        sets = sets_of(rows)
        base = [contrast(r) for r in sets["reverse"]]
        for name, members in sets.items():
            if not members:
                continue
            if len(members) < 2:
                raise SystemExit(f"{path.name}: the set {name} holds one peak")
            values = [contrast(r) for r in members]
            scaled = [contrast(r) / null_scale(r) for r in members]
            top = max(members, key=lambda r: float(r["snr"]))
            compared = name not in ("reverse", "reverse far")
            d, p = kolmogorov_smirnov(values, base) if compared else (math.nan, math.nan)
            # The reversed pass runs the bins backwards, so its excess of the sector's first orbit is -c.
            aligned = kolmogorov_smirnov(values, [-v for v in base]) if compared else (math.nan, math.nan)
            cells = (
                path.stem.removeprefix("peaks-"),
                name,
                len(values),
                f"{statistics.fmean(values):+.3f}",
                f"{statistics.stdev(values):.3f}",
                f"{sum(abs(v) > CUT for v in values) / len(values):.4f}",
                top["snr"],
                f"{contrast(top):+.3f}",
                "-" if math.isnan(d) else f"{d:.3f}",
                "-" if math.isnan(p) else f"{p:.3f}",
                f"{statistics.median(null_scale(r) for r in members):.3f}",
                f"{statistics.fmean(scaled):+.3f}",
                f"{statistics.stdev(scaled):.3f}",
                f"{sum(abs(v) > CUT for v in scaled) / len(scaled):.4f}",
                "-" if not compared else f"{aligned[0]:.3f}",
                "-" if not compared else f"{aligned[1]:.2e}",
            )
            lines.append("\t".join(map(str, cells)))
    return "\n".join(lines) + "\n"


def main() -> None:
    args = sys.argv[1:]
    if len(args) == 4 and args[0] == "extract":
        Path(args[2]).mkdir(parents=True, exist_ok=True)
        (Path(args[2]) / f"peaks-{args[3]}.tsv").write_text(extract(Path(args[1])))
    elif args[:1] == ["table"] and len(args) in (2, 3) and args[2:] in ([], ["--check"]):
        folder, text = Path(args[1]), table(Path(args[1]))
        if len(args) == 2:
            (folder / "contrast.tsv").write_text(text)
        elif (folder / "contrast.tsv").read_text() != text:
            raise SystemExit("contrast.tsv differs from its recomputation")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
