"""The scores of the faint injections that the peak list of their core cuts off (PREDICTION.md, record 23).

Usage: python forced_injection_scores.py wanted TABLES
       python forced_injection_scores.py long ENGINE_ARGS...
       python forced_injection_scores.py table TABLES SIZE=OUT... [--check]
       python forced_injection_scores.py paired TABLES [--check]

A search lists the PEAKS_PER_CORE largest local peaks of a core, and admit3 gives an injection the largest listed
peak within NEAR_IN pixels of its place. An injection whose peak lies under the end of that list has no score, and
the paired gain of background_box_size.py leaves it out or fills it by a convention. wanted prints the cores of
TABLES that hold such an injection at one size or more, one "I J" a line. long runs blind_search_ccd.py as
background_box_size.py faint does, with lists of LONG peaks a core; ENGINE_ARGS are that script's arguments, with OUT
a folder that links the stage 2 files of the CCD, so that the retained core files stay as they are. table reads the
grid7 core files that long left in each OUT and writes TABLES/forced-injections.tsv: for every injection of a core
read, at every size, the retained score and the largest peak of the long list within NEAR_IN pixels, with its rank,
the rows of the list and its smallest value, and TABLES/forced-sources.tsv: the sha256 and the snr rows of each core
file read, which stay outside the repository; --check compares both with the core files given. paired writes
TABLES/paired-forced.tsv and TABLES/missing-forced.tsv:
the tables that paired and missing of background_box_size.py give once each injection without a retained score
takes its long-list score; --check compares them with the recomputation. Both refuse a long list that does not
return a retained score to TOLERANCE, and a filled score that ranks inside the retained list.
"""

from __future__ import annotations

import hashlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import background_box_size as bbs  # noqa: E402

LONG = 2000
# PEAKS_PER_CORE of the engine: the length of a retained list.
LISTED = 200
# The retained tables print three decimals and the core files four.
TOLERANCE = 0.00055
COLUMNS = (*bbs.KEY, "box_px", "core", "retained", "forced", "rank", "list_rows", "list_end")
SOURCE_COLUMNS = ("box_px", "core", "snr_rows", "sha256")
Rows = list[dict[str, str]]


def variant_of(size: int) -> str:
    return "V4" if size == bbs.REFERENCE else f"V4b{size}"


def positive(cell: str) -> bool:
    return float(cell) > 0.0


def wanted(tables: dict[int, bbs.Size]) -> list[str]:
    """The cores that hold an injection without a positive score at one size or more, as engine arguments."""
    cores = {
        bbs.core_of(r["column"], r["row"])
        for size in tables.values()
        for r in size.injections
        if not positive(r["peak_score"])
    }
    return [core.replace(",", " ") for core in sorted(cores, key=lambda c: tuple(map(int, c.split(","))))]


def long_search(args: list[str]) -> None:
    sys.path.insert(0, str(HERE.parent))
    import blind_search_ccd as engine

    if len(engine.GRID7_FACTORS) != len(bbs.FAINT):
        raise SystemExit("the grid7 lattice holds another number of factors")
    engine.GRID7_FACTORS = bbs.FAINT
    engine.PEAKS_PER_CORE = LONG
    sys.argv = [str(HERE.parent / "blind_search_ccd.py"), *args]
    engine.main()


def core_lists(out: Path, size: int) -> tuple[dict[str, Rows], dict[str, Path]]:
    """The snr rows of each grid7 core file that long left in out at one size, and the file of each core."""
    folder = out / f"search3-{variant_of(size)}-grid7"
    lists: dict[str, Rows] = {}
    files: dict[str, Path] = {}
    for path in sorted(folder.glob("core-[0-9]*.tsv")):
        rows = [r for r in bbs.read(path) if r["statistic"] == "snr"]
        if rows:
            lists[rows[0]["core"]] = rows
            files[rows[0]["core"]] = path
    if not lists:
        raise SystemExit(f"{folder} holds no core file")
    return lists, files


def sources(tables: dict[int, bbs.Size], outs: dict[int, Path]) -> str:
    """The digest of every core file that table reads an injection from, so the retained table names its inputs."""
    lines = ["\t".join(SOURCE_COLUMNS)]
    for size in sorted(outs):
        lists, files = core_lists(outs[size], size)
        for core in sorted({bbs.core_of(p["column"], p["row"]) for p in tables[size].injections} & set(lists)):
            digest = hashlib.sha256(files[core].read_bytes()).hexdigest()
            lines.append("\t".join((str(size), core, str(len(lists[core])), digest)))
    return "\n".join(lines) + "\n"


def table(tables: dict[int, bbs.Size], outs: dict[int, Path]) -> str:
    lines = ["\t".join(COLUMNS)]
    for size in sorted(outs):
        lists, _ = core_lists(outs[size], size)
        for place in tables[size].injections:
            core = bbs.core_of(place["column"], place["row"])
            if core not in lists:
                continue
            column, row = float(place["column"]), float(place["row"])
            near = [
                r for r in lists[core] if math.hypot(float(r["column"]) - column, float(r["row"]) - row) <= bbs.NEAR_IN
            ]
            best = max(near, key=lambda r: float(r["value"]), default=None)
            cells = (
                *(place[k] for k in bbs.KEY),
                str(size),
                core,
                place["peak_score"],
                best["value"] if best else "nan",
                best["rank"] if best else "",
                str(len(lists[core])),
                min(lists[core], key=lambda r: float(r["value"]))["value"],
            )
            lines.append("\t".join(cells))
    return "\n".join(lines) + "\n"


def filled(tables: dict[int, bbs.Size], forced: Rows) -> dict[int, bbs.Size]:
    """The sizes with every injection that lacks a retained score given its long-list score, where it has one. forced
    holds one row for every injection of the cores wanted(tables) names, at every size, and each row repeats the
    retained score of its table."""
    held = {
        (size, tuple(r[k] for k in bbs.KEY)): r["peak_score"]
        for size, table in tables.items()
        for r in table.injections
    }
    cores = {tuple(core.split()) for core in wanted(tables)}
    owed = {
        (size, tuple(r[k] for k in bbs.KEY))
        for size, table in tables.items()
        for r in table.injections
        if tuple(bbs.core_of(r["column"], r["row"]).split(",")) in cores
    }
    score: dict[tuple[int, tuple[str, ...]], str] = {}
    seen: set[tuple[int, tuple[str, ...]]] = set()
    for r in forced:
        key = (int(r["box_px"]), tuple(r[k] for k in bbs.KEY))
        if key in seen:
            raise SystemExit(f"the long-list table holds {key} twice")
        seen.add(key)
        if key not in held or r["retained"] != held[key]:
            raise SystemExit(f"the long-list table gives {key} another retained score than its table")
        if positive(r["retained"]):
            if not abs(float(r["forced"]) - float(r["retained"])) <= TOLERANCE:
                raise SystemExit(f"the long list gives {r['forced']} where the retained table has {r['retained']}")
        elif positive(r["forced"]):
            if int(r["rank"]) <= LISTED:
                raise SystemExit(f"a filled score of rank {r['rank']} lies inside the retained list")
            score[key] = f"{float(r['forced']):.3f}"
    if seen != owed:
        raise SystemExit(f"the long-list table lacks {len(owed - seen)} injections and holds {len(seen - owed)} others")
    out = {}
    for size, table in tables.items():
        rows = [
            {**r, "peak_score": score.get((size, tuple(r[k] for k in bbs.KEY)), r["peak_score"])}
            for r in table.injections
        ]
        out[size] = table._replace(injections=rows)
    return out


def paired(folder: Path) -> dict[str, str]:
    tables = filled(bbs.rule_sizes(folder), bbs.read(folder / "forced-injections.tsv"))
    return {"paired-forced.tsv": bbs.paired(tables), "missing-forced.tsv": bbs.missing(tables)}


def main() -> None:
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "wanted":
        print("\n".join(wanted(bbs.rule_sizes(Path(args[1])))))
    elif args[:1] == ["long"] and len(args) > 1:
        long_search(args[1:])
    elif len(args) >= 3 and args[0] == "table" and all("=" in a for a in args[2:] if a != "--check"):
        check = args[-1] == "--check"
        outs = {int(a.split("=", 1)[0]): Path(a.split("=", 1)[1]) for a in args[2:] if a != "--check"}
        folder = Path(args[1])
        sizes = bbs.rule_sizes(folder)
        for name, text in (("forced-injections.tsv", table(sizes, outs)), ("forced-sources.tsv", sources(sizes, outs))):
            if not check:
                (folder / name).write_text(text)
            elif (folder / name).read_text() != text:
                raise SystemExit(f"{name} differs from its recomputation")
    elif args[:1] == ["paired"] and len(args) in (2, 3) and args[2:] in ([], ["--check"]):
        folder = Path(args[1])
        for name, text in paired(folder).items():
            if len(args) == 2:
                (folder / name).write_text(text)
            elif (folder / name).read_text() != text:
                raise SystemExit(f"{name} differs from its recomputation")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
