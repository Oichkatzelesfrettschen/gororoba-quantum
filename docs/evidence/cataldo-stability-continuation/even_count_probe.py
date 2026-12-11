"""Probe: carry the outer Riccati enclosure inward to rho = 1 at two test cases of the even-mode count.

Case P1 is the left-edge box whose Im s range holds 6e-3 (the argmax box of outer-tail-riccati.json), over the whole C
range, from the anchor at rho = 9995 to the ends 396, 5 and 1. Case P2 is the point s = 7e-4 + 3 i at C = 10 (the upper
left corner of the count rectangle), from an anchor at rho = 400 to the ends 5 and 1. Each case calls
outer_tail_riccati.integrate with its step log on and records the enclosure at each end, the least step and the time
spent between ends. The predictions and their reading are in even-count-stop-report.md.

Usage: $PYTHON even_count_probe.py --out FILE
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import outer_tail_riccati as otr  # noqa: E402

ope = otr.ope
KEEP = ("rho_end", "relative_error_bound", "steps", "L_center", "L_box_rad")


def case_setup(case: str) -> tuple[Any, float, list[tuple[float, float]]]:
    """The box, the anchor radius and the end radii of one case."""
    if case == "P1":
        a, b = next((a, b) for a, b in otr.left_edge_boxes() if a.imag <= 6e-3 <= b.imag)
        return otr.Box(a, b, *ope.c_bounds()), otr.RHO_1, [(396.0, 396.0), (5.0, 5.0), (1.0, 1.0)]
    s = complex(7e-4, 3.0)
    c_lo, c_hi = ope.outward("10")
    return otr.Box(s, s, c_lo, c_hi), 400.0, [(5.0, 5.0), (1.0, 1.0)]


def probe(case: str) -> dict[str, Any]:
    """Integrate one case with the step log captured; a SystemExit of the integrator is recorded as a failure."""
    box, rho_1, ends = case_setup(case)
    otr.VERBOSE = True
    log = io.StringIO()
    t0 = time.time()
    out: dict[str, Any] = {"case": case, "box": box.describe(), "rho_1": rho_1}
    with contextlib.redirect_stderr(log):
        try:
            res = otr.integrate(box, rho_1, otr.olver_eps(box, rho_1), ends, otr.potential_terms())
            out["status"] = "completed"
            out["ends"] = [{k: e[k] for k in KEEP if k in e} for e in res["ends"]]
        except SystemExit as exc:
            out["status"] = "failed"
            out["reason"] = str(exc)
    out["seconds"] = round(time.time() - t0, 1)
    rows = []
    for line in log.getvalue().splitlines():
        w = line.split()
        if w[:1] == ["step"]:
            rows.append((float(w[3]), float(w[5]), float(w[11])))
    least = min(rows, key=lambda r: r[1])
    out["step_count"] = len(rows)
    out["least_step"] = {"h": least[1], "rho": least[0]}
    # Time and steps spent inward of rho = 396 (P1) or over the whole run (P2), from the logged clock.
    inner = [r for r in rows if r[0] <= 396.0]
    out["inward_of_396"] = {"steps": len(inner), "seconds": round(rows[-1][2] - inner[0][2], 1) if inner else 0.0}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    rows = otr.cws.ordered_map(probe, ["P1", "P2"], min_items=1)
    rec = {"status": "probe, predictions in even-count-stop-report.md", "cases": rows}
    args.out.write_text(json.dumps(rec, indent=1, sort_keys=True, allow_nan=False) + "\n")
    keys = ("case", "status", "seconds", "step_count", "least_step", "inward_of_396")
    print(json.dumps([{k: r[k] for k in keys} for r in rows], indent=1))


if __name__ == "__main__":
    main()
