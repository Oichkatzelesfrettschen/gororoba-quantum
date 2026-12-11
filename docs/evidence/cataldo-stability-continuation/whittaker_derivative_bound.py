"""Exploratory: the sampled derivative-kernel bound c_1 = sup over t >= sigma >= rho of abs(W(t) / W(sigma))^2.

kappa-uniform-stop-report.md names c_1 as the one constant the outer contraction needs: abs(K(rho, t)) <=
c_1 (t - rho) and abs(d_rho K) <= c_1. This script samples it on the grid of whittaker_kernel_refine.py (abs(kappa) in
MODULI, arg kappa in {3 pi/8, pi/2}, C in STIFFNESS, rho in {5, 20, 36, 400}, 384 geometric points of t from rho to
max(50 / abs(kappa), 10 rho)). For each row it returns max over t of abs(W(t))^2 / min over grid sigma in [rho, t] of
abs(W(sigma))^2. A sample, not an enclosure.

Usage: $PYTHON whittaker_derivative_bound.py [--out FILE]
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

from whittaker_kernel_explore import DPS, MODULI, STIFFNESS  # noqa: E402
from whittaker_kernel_refine import ANGLES, RHOS, T_POINTS  # noqa: E402

from parallel import ordered_map  # noqa: E402


def derivative_bound(item: tuple[str, str, str, int]) -> dict[str, Any]:
    """Sampled c_1 at one (abs(kappa), arg kappa, C, rho), with the t and sigma that attain it."""
    mp.mp.dps = DPS
    mod_s, ang_s, c_s, rho_i = item
    mod = mp.mpf(mod_s)
    kap = mod * mp.expjpi(mp.mpf(ang_s) / 2)
    num, _, den = c_s.partition("/")
    c = mp.mpf(num) / mp.mpf(den or "1")
    mu = mp.sqrt((c * c - 8 * c + 384) / 64 + mp.mpf(1) / 4)
    k = -2 * kap / 3
    rho = mp.mpf(rho_i)
    tmax = max(50 / mod, 10 * rho)
    low, low_at = mp.inf, rho
    worst, t_worst, s_worst = mp.mpf(0), rho, rho
    for i in range(T_POINTS + 1):
        t = rho * (tmax / rho) ** (mp.mpf(i) / T_POINTS)
        amp = abs(mp.whitw(k, mu, 2 * kap * t)) ** 2
        if amp < low:
            low, low_at = amp, t
        ratio = amp / low
        if ratio > worst:
            worst, t_worst, s_worst = ratio, t, low_at
    return {
        "abs_kappa": mod_s,
        "arg_kappa_over_half_pi": ang_s,
        "C": c_s,
        "rho": rho_i,
        "mu": float(mu),
        "c1": float(worst),
        "t_times_abs_kappa": float(t_worst * mod),
        "sigma_times_abs_kappa": float(s_worst * mod),
    }


def build() -> dict[str, Any]:
    items = [(m, a, c, r) for m in MODULI for a in ANGLES for c in STIFFNESS for r in RHOS]
    rows = ordered_map(derivative_bound, items, min_items=1)
    top = max(rows, key=lambda r: r["c1"])
    small = [r for r in rows if float(r["abs_kappa"]) <= 1e-2]
    return {
        "status": "exploratory sample, not an enclosure",
        "grid": {"moduli": MODULI, "angles": ANGLES, "C": STIFFNESS, "rho": RHOS, "t_points": T_POINTS, "dps": DPS},
        "rows": rows,
        "c1_max": top["c1"],
        "argmax": {key: top[key] for key in ("abs_kappa", "arg_kappa_over_half_pi", "C", "rho")},
        "c1_max_abs_kappa_le_1e-2": max(r["c1"] for r in small),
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
