"""Exploratory: a bound on the Whittaker Volterra kernel of the outer even equation, uniform in kappa.

For rho >= rho_b the outer even equation reads u'' = (kappa^2 (1 + (4/3) / rho) + V_inf / rho^2 + delta V) u, with
kappa = s / sqrt(3), V_inf = mu^2 - 1/4 and abs(delta V) <= 14.3586 / rho^3 on rho >= 5 for every C in [16/5, 10]
(outer-potential-exact.md). Without delta V the equation is Whittaker's in z = 2 kappa rho with k = -2 kappa / 3, so
the decaying solution is W_(k,mu)(2 kappa rho), and the decaying solution of the full equation solves the Volterra
equation h(rho) = 1 + int_rho^inf K(rho, t) delta V(t) h(t) dt for h = u / W, with
K(rho, t) = G(rho, t) W(t) / W(rho) and G the Green kernel built from W and M_(k,mu). If
abs(K(rho, t)) <= c min(t, 1 / abs(kappa)) for t >= rho >= rho_b, uniformly on the closed sector 0 <= arg kappa <= pi/2,
then the Neumann series converges once c * 14.3586 / rho_b < 1, uniformly down to kappa = 0. Here
mu^2 = 6 + (C - 4)^2 / 64, so mu runs over [sqrt(6), 2.562] and reaches sqrt(6) at C = 4. A bound on the logarithmic
derivative u' / u needs the same control of the rho-derivative of K, which the sample leaves out.

The script samples c on a grid of abs(kappa), arg kappa, C, rho and t, in mpmath at 40 digits. It is a sample, not an
enclosure: a value between grid points or outside the sampled ranges can exceed the reported maximum. It takes the
modulus of K, so the sign convention of the Wronskian does not enter.

Usage: $PYTHON whittaker_kernel_explore.py [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import mpmath as mp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

from parallel import ordered_map  # noqa: E402

DPS = 40
MODULI = ("1e-4", "1e-3", "1e-2", "0.1", "0.75")
ANGLES = ("0", "0.25", "0.5", "0.75", "1")  # arg kappa in units of pi/2
STIFFNESS = ("16/5", "3.2770224", "4", "10")
RHOS = (5, 20, 36)
T_POINTS = 48
MAJORANT = mp.mpf("14.3586")


def kernel_ratio(item: tuple[str, str, str]) -> dict[str, Any]:
    """Largest sampled abs(K(rho, t)) / min(t, 1 / abs(kappa)) at one (abs(kappa), arg kappa, C)."""
    mp.mp.dps = DPS
    mod_s, ang_s, c_s = item
    mod = mp.mpf(mod_s)
    kap = mod * mp.expjpi(mp.mpf(ang_s) / 2)
    num, _, den = c_s.partition("/")
    c = mp.mpf(num) / mp.mpf(den or "1")
    mu = mp.sqrt((c * c - 8 * c + 384) / 64 + mp.mpf(1) / 4)
    k = -2 * kap / 3
    wr = -mp.gamma(1 + 2 * mu) / mp.gamma(mp.mpf(1) / 2 + mu - k) * 2 * kap
    worst = mp.mpf(0)
    for rho in RHOS:
        w0, m0 = mp.whitw(k, mu, 2 * kap * rho), mp.whitm(k, mu, 2 * kap * rho)
        tmax = max(50 / mod, 10 * mp.mpf(rho))
        for i in range(1, T_POINTS + 1):
            t = rho * (tmax / rho) ** (mp.mpf(i) / T_POINTS)
            wt, mt = mp.whitw(k, mu, 2 * kap * t), mp.whitm(k, mu, 2 * kap * t)
            kk = abs((w0 * mt - m0 * wt) / wr * wt / w0)
            worst = max(worst, kk / min(t, 1 / mod))
    return {"abs_kappa": mod_s, "arg_kappa_over_half_pi": ang_s, "C": c_s, "mu": float(mu), "max_ratio": float(worst)}


def build() -> dict[str, Any]:
    rows = ordered_map(kernel_ratio, [(m, a, c) for m in MODULI for a in ANGLES for c in STIFFNESS], min_items=1)
    c_max = max(r["max_ratio"] for r in rows)
    return {
        "status": "exploratory sample, not an enclosure",
        "grid": {"moduli": MODULI, "angles": ANGLES, "C": STIFFNESS, "rho": RHOS, "t_points": T_POINTS, "dps": DPS},
        "rows": rows,
        "c_max": c_max,
        "rho_b_for_contraction_one_half": float(2 * c_max * MAJORANT),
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
