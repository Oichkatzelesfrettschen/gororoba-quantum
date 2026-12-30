"""How wrong the search is about the motion of a faint body: bodies planted in the real images, by score.

Usage: faint_motion.py plant SECTOR BINNED STAGE2 WORK [CORES]
       faint_motion.py collect WORK
       faint_motion.py report [--check]

plant    16 bodies in each core of 256 px, searched as the forward pass of V4 was, one core after another; WORK keeps
         the peak tables. CORES is a list like 0,0;3,5; without it the 32 cores i, j with an even sum
collect  the peak nearest each body within CLOSE pixels and the error of its mean motion; faint-motion/SECTOR.tsv
report   the errors by score, and the links of the four known bodies and the leads under them

Bodies lie 64 px apart, at rest but for the view from TESS, at the distances and rows of factors of a Latin square; no
random number is drawn. The record is PREDICTIONS-faint-motion.md.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import blind_search_ccd as ccd  # noqa: E402
import one_sector_set as one  # noqa: E402
import sector_link_control as control  # noqa: E402

OUT = HERE / "faint-motion"
FACTORS = (0.55, 0.65, 0.75, 0.9)  # of 0.91 e/s
DISTANCES = (28.0, 45.0, 60.0, 80.0)  # the first inside the 30 au where the trials begin, as 2003 UP292 is
FIRST, STEP = 32, 64  # pixels of the first body in a core and between two
CLOSE = 2.0
NAMES = {"19": "ccd4", "45": "45"}
EVERY = [(i, j) for j in range(8) for i in range(8) if (i + j) % 2 == 0]
LEAST, MISS = 5.0, 2.8  # the least score of a peak; the error of 2003 UP292 in arcsec a day
BINS = ((5.0, 5.5), (5.5, 6.5), (6.5, 7.5), (7.5, 9.0), (9.0, 20.0))
FOUND = ("score", "found_au", "d_column", "d_row", "d_east", "d_north", "orbit1", "orbit2")

Site = tuple[int, int, float, float]


def sites_of(i: int, j: int, c0: int, r0: int) -> list[Site]:
    """Raw column and row at the middle time, factor and distance of the bodies of one core."""
    out = []
    for b in range(4):
        for a in range(4):
            factor, distance = FACTORS[(a + b + i) % 4], DISTANCES[(a + 2 * b + j) % 4]
            out.append((i * ccd.CORE + FIRST + STEP * a + c0, j * ccd.CORE + FIRST + STEP * b + r0, factor, distance))
    return out


def around(i: int, j: int, c0: int, r0: int) -> list[Site]:
    """The bodies of a core and of the cores beside it, whose light its margins hold."""
    near = [(p, q) for q in range(j - 1, j + 2) for p in range(i - 1, i + 2) if 0 <= p < 8 and 0 <= q < 8]
    return [s for p, q in near for s in sites_of(p, q, c0, r0)]


def plant(sector: str, binned: Path, stage2: Path, work: Path, cores: list[tuple[int, int]]) -> None:
    ccd.set_sector(sector)
    ccd.set_camera("1")
    ccd.set_ccd("4" if sector == "19" else "3")
    work.mkdir(parents=True, exist_ok=True)
    for name in ("mosaic.npy", "grids.npy", "tiles.json", "tiles", sector):
        if not (work / name).exists():
            (work / name).symlink_to((stage2 / name).resolve())
    for i, j in cores:
        if (ccd.search_folder(work, "grid7", "stage3", "V4") / f"core-{i}-{j}.tsv").exists():
            continue
        began = time.time()
        with mock.patch.object(ccd, "grid7_injections", lambda c0, r0, i=i, j=j: around(i, j, c0, r0)):
            ccd.search_cores(binned, work, ["grid7"], [(i, j)], "stage3", "V4", batch_wcs=True)
        print(f"{sector} core {i},{j}: {time.time() - began:.0f} s", flush=True)


def collect(work: Path) -> None:
    """Each planted body with the highest peak within CLOSE pixels of it, and the errors of the place and the motion."""
    held = dict(zip(NAMES, one.sectors(), strict=True))
    OUT.mkdir(exist_ok=True)
    for sector, where in NAMES.items():
        rows: list[dict[str, Any]] = []
        for i, j in EVERY:
            text = control.table(work / sector / "search3-V4-grid7" / f"core-{i}-{j}.tsv")
            listed = [r for r in text if r["statistic"] == "snr" and float(r["value"]) >= LEAST]
            spots = np.array([[float(r["column"]), float(r["row"])] for r in listed]).reshape(-1, 2)
            for column, row, factor, distance in sites_of(i, j, 45, 1):
                entry: dict[str, Any] = {"column": column, "row": row, "factor": factor, "delta_au": distance}
                near = np.flatnonzero(np.linalg.norm(spots - [column, row], axis=1) <= CLOSE)
                if not len(near):
                    rows.append(entry | dict.fromkeys(FOUND, "-"))
                    continue
                best = max((listed[k] for k in near), key=lambda r: float(r["value"]))
                rate = one.of_peaks([best], where)[1][0]
                line = one.of_peaks([{**best, "column": str(column), "row": str(row)}], where)[0]
                slip = rate - control.trial_motion(line, np.array([distance]), np.zeros((1, 2)), held[sector])[0]
                values = (best["value"], best["delta_au"], int(best["column"]) - column, int(best["row"]) - row)
                values += (f"{slip[0]:.3f}", f"{slip[1]:.3f}", best["orbit1"], best["orbit2"])
                rows.append(entry | dict(zip(FOUND, values, strict=True)))
        control.write(OUT / f"{sector}.tsv", rows)
        print(sector, len(rows), "planted,", sum(r["score"] != "-" for r in rows), "found")


def rms(v: np.ndarray) -> float:
    return float(np.sqrt((v * v).mean())) if v.size else float("nan")


def found(sector: str) -> dict[str, np.ndarray]:
    rows = control.table(OUT / f"{sector}.tsv")
    if len(rows) != 16 * len(EVERY):
        raise SystemExit(f"{len(rows)} planted bodies in sector {sector}")
    names = ("delta_au", *FOUND)
    return {k: np.array([float(r[k]) for r in rows if r["score"] != "-"]) for k in names}


def reading() -> str:
    text = []
    for name, some in (*((f"sector {s}", (s,)) for s in NAMES), ("both sectors", tuple(NAMES))):
        held = [found(s) for s in some]
        d = {k: np.concatenate([h[k] for h in held]) for k in held[0]}
        slip = np.stack([d["d_east"], d["d_north"]], 1)
        text.append(f"{name}: {len(slip)} bodies found of {16 * len(EVERY) * len(some)}")
        for low, high in BINS:
            m = (d["score"] >= low) & (d["score"] < high)
            line = f"  score {low:g} to {high:g}: {m.sum()} bodies"
            if m.any():
                worst = np.abs(slip[m]).max(1)
                line += f", rms east {rms(slip[m, 0]):.2f} north {rms(slip[m, 1]):.2f} both {rms(slip[m]):.2f}, "
                line += (
                    f"median of the larger {np.median(worst):.2f}, {np.mean(worst >= MISS):.3f} off by {MISS:g} or more"
                )
            text.append(line)
        some_score = (d["score"] >= 5.5) & (d["score"] < 7.5)
        near, far = some_score & (d["delta_au"] < 30), some_score & (d["delta_au"] > 30)
        text.append(
            f"  score 5.5 to 7.5: rms {rms(slip[near]):.2f} of {near.sum()} at 28 au, "
            f"{rms(slip[far]):.2f} of {far.sum()} beyond"
        )
    return "\n".join(text) + "\n"


def main(argv: list[str]) -> int:
    if argv[:1] == ["plant"] and len(argv) in (5, 6):
        cores = [(int(c.split(",")[0]), int(c.split(",")[1])) for c in argv[5].split(";")] if len(argv) == 6 else EVERY
        plant(argv[1], Path(argv[2]), Path(argv[3]), Path(argv[4]), cores)
        return 0
    if argv[:1] == ["collect"] and len(argv) == 2:
        collect(Path(argv[1]))
        return 0
    if argv == ["report"]:
        (OUT / "reading.txt").write_text(reading())
        print(reading(), end="")
        return 0
    if argv == ["report", "--check"]:
        same = (OUT / "reading.txt").read_text() == reading()
        print("the retained text" if same else "NOT the retained text")
        return int(not same)
    raise SystemExit(__doc__)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
