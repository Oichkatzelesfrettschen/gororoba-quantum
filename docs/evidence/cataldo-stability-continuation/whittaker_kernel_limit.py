"""Exploratory: the Whittaker Volterra kernel ratio at k = 0, the test of the small-kappa lead of
kappa-uniform-stop-report.md.

The lead states that as kappa -> 0 with abs(kappa) rho small, the ratio abs(K(rho, t)) / min(t, 1 / abs(kappa)) depends
on x = abs(kappa) t alone, with supremum near 1.2469 at x near 3.84 for C = 10 on the imaginary axis. This script sets
the Coulomb parameter k to 0 exactly, takes abs(kappa) = 1e-8 and rho = 5 (abs(kappa) rho = 5e-8), and evaluates the
same kernel as whittaker_kernel_explore.py on 4000 geometric points of x in [1e-2, 50], for C in {4, 10} and five
angles of kappa. It also evaluates x abs(I_mu(i x) K_mu(i x)) on the same points at arg kappa = pi/2, the closed form a
reviewer derived from DLMF 13.18.8 and 13.18.9. A sample, not an enclosure.

Usage: $PYTHON whittaker_kernel_limit.py [--out FILE]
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
ABS_KAPPA = "1e-8"
RHO = 5
X_POINTS = 4000
X_RANGE = ("1e-2", "50")
ANGLES = ("0", "0.25", "0.5", "0.75", "1")  # arg kappa in units of pi/2
STIFFNESS = ("4", "10")


def limit_ratio(item: tuple[str, str]) -> dict[str, Any]:
    """Largest sampled ratio at k = 0 over the x grid, with its x, at one (arg kappa, C)."""
    mp.mp.dps = DPS
    ang_s, c_s = item
    mod = mp.mpf(ABS_KAPPA)
    kap = mod * mp.expjpi(mp.mpf(ang_s) / 2)
    c = mp.mpf(c_s)
    mu = mp.sqrt((c * c - 8 * c + 384) / 64 + mp.mpf(1) / 4)
    k = mp.mpf(0)
    wr = -mp.gamma(1 + 2 * mu) / mp.gamma(mp.mpf(1) / 2 + mu - k) * 2 * kap
    rho = mp.mpf(RHO)
    w0, m0 = mp.whitw(k, mu, 2 * kap * rho), mp.whitm(k, mu, 2 * kap * rho)
    x_lo, x_hi = (mp.mpf(v) for v in X_RANGE)
    worst, x_worst, closed_worst, closed_x, gap = mp.mpf(0), x_lo, mp.mpf(0), x_lo, mp.mpf(0)
    for i in range(X_POINTS + 1):
        x = x_lo * (x_hi / x_lo) ** (mp.mpf(i) / X_POINTS)
        t = x / mod
        wt, mt = mp.whitw(k, mu, 2 * kap * t), mp.whitm(k, mu, 2 * kap * t)
        ratio = abs((w0 * mt - m0 * wt) / wr * wt / w0) / min(t, 1 / mod)
        if ratio > worst:
            worst, x_worst = ratio, x
        if ang_s == "1" and x >= 1:
            closed = x * abs(mp.besseli(mu, 1j * x) * mp.besselk(mu, 1j * x))
            gap = max(gap, abs(closed - ratio))
            if closed > closed_worst:
                closed_worst, closed_x = closed, x
    out: dict[str, Any] = {
        "arg_kappa_over_half_pi": ang_s,
        "C": c_s,
        "mu": float(mu),
        "max_ratio": float(worst),
        "x_at_max": float(x_worst),
    }
    if ang_s == "1":
        out.update(
            {
                "closed_form_max": float(closed_worst),
                "closed_form_x_at_max": float(closed_x),
                "closed_form_max_gap_x_ge_1": float(gap),
            }
        )
    return out


def build() -> dict[str, Any]:
    rows = ordered_map(limit_ratio, [(a, c) for a in ANGLES for c in STIFFNESS], min_items=1)
    return {
        "status": "exploratory sample, not an enclosure",
        "grid": {
            "abs_kappa": ABS_KAPPA,
            "rho": RHO,
            "x_points": X_POINTS,
            "x_range": X_RANGE,
            "angles": ANGLES,
            "C": STIFFNESS,
            "k": 0,
            "dps": DPS,
        },
        "rows": rows,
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
