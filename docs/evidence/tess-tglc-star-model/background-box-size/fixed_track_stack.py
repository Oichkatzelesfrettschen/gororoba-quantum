"""Producer of a fixed-track table: the targets of one CCD from a search at a small box, their stacked sums at the
fixed place and trial track under V4 and under the small box, and the table that fixed_track_reads.py reads
(PREDICTION.md, record 12 and its third amendment).

Usage: python fixed_track_stack.py targets RUN ADMIT VARIANT [BODIES] > TARGETS
       python fixed_track_stack.py read BINNED RUN TARGETS RESULT I J VARIANT --ccd N
       python fixed_track_stack.py table TARGETS VARIANT RESULT... > TABLE

RUN is the output directory of blind_search_ccd.py search3 under --variant VARIANT with the forward, reverse and
grid7 passes (the grid7 pass through background_box_size.py faint), ADMIT the directory admit3 wrote for it. targets
lists every snr peak of the forward and of the reversed core tables with snr of READ_FLOOR or more, the LEADING
largest peaks of each core and pass whatever their snr, every forward peak within NEAR pixels of a catalogued known
body whatever its snr (kind body, or census when the admit table gives the body no peak), and for each injection its
nearest grid7 snr peak within NEAR pixels, the larger at equal distance; an injection without one is left out and
counted on stderr. The known bodies are those of ADMIT's known-bodies-recovered.tsv and of BODIES, a table with the
columns name, column and row for the bodies a catalog check names at forward peaks. It refuses a core table that
lists no peak under READ_FLOOR, since a peak of READ_FLOOR or more could then be unread.

read needs the card: for the targets of core I, J it stacks each target's trial track under V4 and VARIANT and
writes to RESULT the score sum U, the flux sum F, the weight sum W, the median of W over the core for the same track
and the number of trial tracks that match the target, keyed by pass and place. It skips a pass RESULT already holds.

table refuses a target that matches no trial track or more than one, a place its stack does not cover, a weight sum
that is not positive, and a robust score under VARIANT further than ROBUST_TOLERANCE from the search's own; flux is
F / W, and robust U / sqrt(kappa W).
targets reads the core tables over the process pool; table reduces the targets in one serial loop.
"""

from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
from background_box_size import FAINT, NEAR  # noqa: E402
from fixed_track_reads import READ_FLOOR  # noqa: E402

from parallel import ordered_map  # noqa: E402

WIDE = "V4"
LEADING = 3
KIND = {"forward": "forward", "reverse": "reversed", "grid7": "injected"}
# The peak tables print the robust score to four decimals.
ROBUST_TOLERANCE = 1e-3
COLUMNS = (
    "kind",
    "pass",
    "core",
    "column",
    "row",
    "delta_au",
    "snr_b7",
    "factor_of_0.91_e_s",
    "name",
    "injected_column",
    "injected_row",
    "injected_amplitude",
    "flux_b15",
    "flux_b7",
    "weight_b15",
    "weight_b7",
    "typical_weight_b15",
    "typical_weight_b7",
    "robust_b15",
    "robust_b7",
)
Target = dict[str, Any]


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def core_peaks(item: tuple[str, str]) -> list[Target]:
    """The snr peaks of one core table of the pass item[1], the largest first."""
    path, mode = Path(item[0]), item[1]
    core = [r for r in rows(path) if r["statistic"] == "snr"]
    if not core or min(float(r["value"]) for r in core) >= READ_FLOOR:
        raise ValueError(f"{path.name} of the {mode} pass lists no peak under {READ_FLOOR}")
    found: list[Target] = []
    for r in core:
        i, j = (int(x) for x in r["core"].split(","))
        found.append(
            {
                "mode": mode,
                "i": i,
                "j": j,
                "column": int(r["column"]),
                "row": int(r["row"]),
                "delta": float(r["delta_au"]),
                "ve": float(r["v_east_au_day"]),
                "vn": float(r["v_north_au_day"]),
                "snr": float(r["value"]),
                "robust": float(r["other"]),
            }
        )
    return found


def peaks(run: Path, variant: str, mode: str) -> list[Target]:
    """The snr peaks of every core table of one pass, read over the process pool."""
    tables = sorted(str(p) for p in (run / f"search3-{variant}-{mode}").glob("core-*-*.tsv"))
    if not tables:
        raise ValueError(f"the {mode} pass holds no core table")
    return [peak for core in ordered_map(core_peaks, [(path, mode) for path in tables], min_items=2) for peak in core]


def taken(found: list[Target]) -> list[Target]:
    """The peaks of one pass that the read takes: READ_FLOOR or more, and the LEADING largest of each core."""
    cores: dict[tuple[int, int], list[Target]] = {}
    for peak in found:
        cores.setdefault((peak["i"], peak["j"]), []).append(peak)
    lead = {id(p) for core in cores.values() for p in sorted(core, key=lambda p: -p["snr"])[:LEADING]}
    return [peak for peak in found if peak["snr"] >= READ_FLOOR or id(peak) in lead]


def key(target: Target, variant: str) -> str:
    """The key of a target's sums under one variant: its pass and place, which a relabeled target keeps."""
    return f"{target['mode']} {target['column']} {target['row']} {variant}"


def apart(peak: Target, column: float, row: float) -> float:
    return math.hypot(peak["column"] - column, peak["row"] - row)


def targets(run: Path, admit: Path, variant: str, checked: Path | None = None) -> tuple[list[Target], int]:
    """The targets of the fixed-track read and the number of injections without a peak."""
    out: list[Target] = []
    # A body carries the lines on bodies when the admit table gives it a forward peak or a catalog check names it.
    census = rows(admit / "known-bodies-recovered.tsv")
    bodies = [(r["name"], float(r["column"]), float(r["row"]), r["peak_score"] != "nan") for r in census]
    bodies += [(r["name"], float(r["column"]), float(r["row"]), True) for r in (rows(checked) if checked else [])]
    forward = peaks(run, variant, "forward")
    read_anyway = {id(peak) for peak in taken(forward)}
    for peak in forward:
        claims = [(lined, name) for name, column, row, lined in bodies if apart(peak, column, row) <= NEAR]
        if claims:
            lined, name = max(claims, key=lambda body: body[0])
            out.append({**peak, "kind": "body" if lined else "census", "name": name})
        elif id(peak) in read_anyway:
            out.append({**peak, "kind": "forward"})
    out += [{**p, "kind": "reversed"} for p in taken(peaks(run, variant, "reverse"))]
    lattice = peaks(run, variant, "grid7")
    missing = 0
    for r in rows(admit / "injections-grid7.tsv"):
        column, row = float(r["column"]), float(r["row"])
        close = [p for p in lattice if apart(p, column, row) <= NEAR]
        if not close:
            missing += 1
            continue
        peak = min(close, key=lambda p: (apart(p, column, row), -p["snr"]))
        out.append(
            {
                **peak,
                "kind": "injected",
                "factor": float(r["factor_of_0.91_e_s"]),
                "injected_column": int(r["column"]),
                "injected_row": int(r["row"]),
            }
        )
    return out, missing


def read(
    binned: Path, run: Path, listed: list[Target], result: Path, core: tuple[int, int], variant: str, ccd: int
) -> None:
    """Stack the trial track of every target of one core under V4 and the variant (card)."""
    import time

    import numpy as np

    sys.path.insert(0, str(HERE.parent))
    import blind_search_ccd as engine

    engine.set_ccd(ccd)
    if len(engine.GRID7_FACTORS) != len(FAINT):
        raise SystemExit("the grid7 lattice holds another number of factors")
    engine.GRID7_FACTORS = FAINT
    kappa = engine.huber_kappa()
    done = json.loads(result.read_text()) if result.exists() else {}
    groups: dict[tuple[str, int, int], list[Target]] = {}
    for t in listed:
        if (t["i"], t["j"]) == core:
            groups.setdefault((t["mode"], t["i"], t["j"]), []).append(t)
    tiles = engine._tiles(run)
    grids = np.load(run / "grids.npy")

    def near(a: float, c: float) -> bool:
        # The core tables print a velocity to seven significant digits.
        return abs(a - c) <= 2e-6 * abs(c) + 1e-12

    for (mode, i, j), members in sorted(groups.items()):
        if all(key(t, v) in done for t in members for v in (WIDE, variant)):
            continue
        for name in (WIDE, variant):
            start = time.perf_counter()
            prep = engine.prepare_core(binned, run, mode, i, j, detector="stage3", variant=name)
            gpu = engine.GpuStack(prep.u, prep.f, prep.w, (prep.w > 0).astype(np.float64), prep.split, prep.pad)
            min_cover = engine.s19.MIN_COVERAGE * len(prep.times)
            y0, y1, x0, x1 = prep.window
            middle = (prep.column0 + (engine.CORE - 1) / 2, prep.row0 + (engine.CORE - 1) / 2)

            def off(tile: dict[str, Any], middle: tuple[float, float] = middle) -> float:
                return math.hypot(tile["left"] + 69.5 - middle[0], tile["bottom"] + 69.5 - middle[1])

            per_flux = 1.0 / float(engine.centre_kernel(grids[min(tiles, key=off)["k"]]).sum())
            for t in members:
                hits = [
                    k
                    for k, (d, v, s) in enumerate(prep.trials)
                    if abs(d - t["delta"]) < 6e-4
                    and near(float(v @ prep.east), t["ve"])
                    and near(float(v @ prep.north), t["vn"])
                ]
                entry: dict[str, Any] = {"trial_matches": len(hits)}
                if hits:
                    shifts = prep.trials[hits[0]][2]
                    yw, xw = t["row"] - prep.row0, t["column"] - prep.column0
                    tot = gpu.stack(shifts[:, 0], shifts[:, 1])[:, :, y0:y1, x0:x1].sum(0)
                    ok = (tot[3] >= min_cover) & (tot[2] > 0)
                    u, f, w = (float(tot[a, yw, xw]) for a in range(3))
                    entry.update({"ok": bool(ok[yw, xw]), "U": u, "F": f, "W": w, "kappa": float(kappa)})
                    entry["window_median_W"] = float(tot[2][ok].median())
                    if t["kind"] == "injected":
                        entry["injected_amplitude"] = t["factor"] * engine.GRID7_UNIT_FLUX * per_flux
                done[key(t, name)] = entry
            del gpu, prep
            engine.release_gpu()
            print(
                mode, f"{i},{j}", name, len(members), "targets", round(time.perf_counter() - start, 1), "s", flush=True
            )
        result.write_text(json.dumps(done))


def table(listed: list[Target], results: dict[str, dict[str, Any]], variant: str) -> str:
    """The fixed-track table of the targets from the stacked sums of read."""

    def g(value: float) -> str:
        return f"{value:.7g}"

    lines = ["\t".join(COLUMNS)]
    for t in listed:
        wide, narrow = results[key(t, WIDE)], results[key(t, variant)]
        place = f"{t['mode']} ({t['column']}, {t['row']})"
        if wide["trial_matches"] != 1 or narrow["trial_matches"] != 1:
            raise ValueError(f"{place} matches {wide['trial_matches']} and {narrow['trial_matches']} trial tracks")
        if not (wide["ok"] and narrow["ok"]):
            raise ValueError(f"{place} lies outside the coverage of its stack")
        sums = [e[name] for e in (wide, narrow) for name in ("U", "F", "W", "kappa", "window_median_W")]
        if not all(math.isfinite(value) for value in (*sums, t["robust"])):
            raise ValueError(f"{place} has a sum or a search score that is not finite")
        if not (
            wide["W"] > 0.0 and narrow["W"] > 0.0 and wide["window_median_W"] > 0.0 and narrow["window_median_W"] > 0.0
        ):
            raise ValueError(f"{place} has a weight sum that is not positive")
        robust = [e["U"] / math.sqrt(e["kappa"] * e["W"]) for e in (wide, narrow)]
        if abs(robust[1] - t["robust"]) > ROBUST_TOLERANCE:
            raise ValueError(f"{place} reads robust {robust[1]:.4f} where the search has {t['robust']:.4f}")
        injected = t["kind"] == "injected"
        cells = (
            t["kind"],
            t["mode"],
            f"{t['i']},{t['j']}",
            str(t["column"]),
            str(t["row"]),
            g(t["delta"]),
            f"{t['snr']:.4f}",
            str(t["factor"]) if injected else "-",
            t.get("name", "-"),
            str(t["injected_column"]) if injected else "-",
            str(t["injected_row"]) if injected else "-",
            g(wide["injected_amplitude"]) if injected else "-",
            g(wide["F"] / wide["W"]),
            g(narrow["F"] / narrow["W"]),
            g(wide["W"]),
            g(narrow["W"]),
            g(wide["window_median_W"]),
            g(narrow["window_median_W"]),
            g(robust[0]),
            g(robust[1]),
        )
        lines.append("\t".join(cells))
    return "\n".join(lines) + "\n"


def main() -> None:
    args = sys.argv[1:]
    ccd = None
    if "--ccd" in args[:-1]:
        at = args.index("--ccd")
        ccd = int(args[at + 1])
        del args[at : at + 2]
    command, *rest = args or [""]
    if command == "targets" and len(rest) in (3, 4) and ccd is None:
        listed, missing = targets(Path(rest[0]), Path(rest[1]), rest[2], Path(rest[3]) if len(rest) == 4 else None)
        print(f"{len(listed)} targets; {missing} injections without a peak within {NEAR} pixels", file=sys.stderr)
        print(json.dumps(listed))
    elif command == "read" and len(rest) == 7 and ccd is not None:
        listed = json.loads(Path(rest[2]).read_text())
        read(Path(rest[0]), Path(rest[1]), listed, Path(rest[3]), (int(rest[4]), int(rest[5])), rest[6], ccd)
    elif command == "table" and len(rest) >= 3 and ccd is None:
        results: dict[str, dict[str, Any]] = {}
        for name in rest[2:]:
            results.update(json.loads(Path(name).read_text()))
        print(table(json.loads(Path(rest[0]).read_text()), results, rest[1]), end="")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
