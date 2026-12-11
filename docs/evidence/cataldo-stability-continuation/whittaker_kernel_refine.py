"""Exploratory: a finer sample of the Whittaker Volterra kernel bound near the imaginary axis.

Successor sample of whittaker_kernel_explore.py for prediction K1 of kappa-uniform-stop-report.md. It takes the same
ratio abs(K(rho, t)) / min(t, 1 / abs(kappa)), with K(rho, t) = G(rho, t) W(t) / W(rho) and G the Green kernel built
from W_(k,mu) and M_(k,mu) at k = -2 kappa / 3, on the two angles nearest the imaginary axis (arg kappa = 3 pi/8 and
pi/2), at 384 points of t per row in place of 48 and with rho in {5, 20, 36, 400}. Each item is one (abs(kappa),
arg kappa, C, rho), and the record keeps the t of each row's maximum. A sample, not an enclosure: a value between grid
points or beyond t_max = max(50 / abs(kappa), 10 rho) can exceed the reported maximum.

Usage: $PYTHON whittaker_kernel_refine.py [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import mpmath as mp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

from whittaker_kernel_explore import DPS, MAJORANT, MODULI, STIFFNESS  # noqa: E402

from parallel import ordered_map  # noqa: E402

ANGLES = ("0.75", "1")  # arg kappa in units of pi/2
RHOS = (5, 20, 36, 400)
T_POINTS = 384


def kernel_ratio(item: tuple[str, str, str, int]) -> dict[str, Any]:
    """Largest sampled abs(K(rho, t)) / min(t, 1 / abs(kappa)) at one (abs(kappa), arg kappa, C, rho)."""
    mp.mp.dps = DPS
    mod_s, ang_s, c_s, rho_i = item
    mod = mp.mpf(mod_s)
    kap = mod * mp.expjpi(mp.mpf(ang_s) / 2)
    num, _, den = c_s.partition("/")
    c = mp.mpf(num) / mp.mpf(den or "1")
    mu = mp.sqrt((c * c - 8 * c + 384) / 64 + mp.mpf(1) / 4)
    k = -2 * kap / 3
    wr = -mp.gamma(1 + 2 * mu) / mp.gamma(mp.mpf(1) / 2 + mu - k) * 2 * kap
    rho = mp.mpf(rho_i)
    w0, m0 = mp.whitw(k, mu, 2 * kap * rho), mp.whitm(k, mu, 2 * kap * rho)
    tmax = max(50 / mod, 10 * rho)
    worst, t_worst = mp.mpf(0), rho
    for i in range(1, T_POINTS + 1):
        t = rho * (tmax / rho) ** (mp.mpf(i) / T_POINTS)
        wt, mt = mp.whitw(k, mu, 2 * kap * t), mp.whitm(k, mu, 2 * kap * t)
        ratio = abs((w0 * mt - m0 * wt) / wr * wt / w0) / min(t, 1 / mod)
        if ratio > worst:
            worst, t_worst = ratio, t
    return {
        "abs_kappa": mod_s,
        "arg_kappa_over_half_pi": ang_s,
        "C": c_s,
        "rho": rho_i,
        "mu": float(mu),
        "max_ratio": float(worst),
        "t_at_max_times_abs_kappa": float(t_worst * mod),
    }


def build() -> dict[str, Any]:
    items = [(m, a, c, r) for m in MODULI for a in ANGLES for c in STIFFNESS for r in RHOS]
    rows = ordered_map(kernel_ratio, items, min_items=1)
    top = max(rows, key=lambda r: r["max_ratio"])
    return {
        "status": "exploratory sample, not an enclosure",
        "grid": {"moduli": MODULI, "angles": ANGLES, "C": STIFFNESS, "rho": RHOS, "t_points": T_POINTS, "dps": DPS},
        "rows": rows,
        "c_max": top["max_ratio"],
        "argmax": {key: top[key] for key in ("abs_kappa", "arg_kappa_over_half_pi", "C", "rho")},
        "rho_b_for_contraction_one_half": float(2 * mp.mpf(top["max_ratio"]) * MAJORANT),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    text = json.dumps(build(), indent=1, sort_keys=True) + "\n"
    if args.out:
        args.out.write_text(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
