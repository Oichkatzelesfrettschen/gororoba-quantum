"""A C / B^2 of arXiv 2612.30255 along the scaling ray through the minimum that ds-frontier fits.

The ray is (X, Y) -> rho^(5/2) (X, Y), (U, V, F, W, Z) -> rho (U, V, F, W, Z), eq. (minimum-rhoscaling) of the paper,
and the energy is `value_gradient` of ds-frontier's section5/check_minimum.py (commit 17e778f), which is not vendored.
The script samples the energy at 49 points |log rho| <= 0.12 and fits A rho^-18 - B rho^-21 + C rho^-24, once with the
shears set to zero and once with the shears of the minimum; the second fit is repeated with a rho^(-39/2) term, whose
coefficient is compared with the shear cross terms of the fluxes r_1 and r_2. At zero shears the fitted coefficients are
also compared with the formulas of eq. (minimum-abccoefficients) at the same winding cutoff.

Usage:
    "$PYTHON" docs/evidence/gpt-ada-crosswalk/ds_frontier_ray_fit.py DS_FRONTIER/section5 [--cutoff 3800]
"""

from __future__ import annotations

import argparse
import functools
import importlib
import platform
import sys
from pathlib import Path
from typing import Any

import numpy as np
import scipy

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))

from parallel import ordered_map  # noqa: E402

RAY = np.array([2.5, 2.5, 1, 1, 1, 1, 1])
WINDOW = (1 / 4, 49 / 192)


@functools.lru_cache(maxsize=1)
def energy_model(section5: str, cutoff: float) -> tuple[Any, np.ndarray]:
    """check_minimum of ds-frontier and its winding representatives; each worker builds them once."""
    if section5 not in sys.path:
        sys.path.insert(0, section5)
    model = importlib.import_module("check_minimum")
    return model, model.images(cutoff)


def energy(item: tuple[str, float, tuple[float, ...]]) -> float:
    section5, cutoff, point = item
    model, images = energy_model(section5, cutoff)
    return float(model.value_gradient(np.array(point), images)[0])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("section5", type=Path)
    parser.add_argument("--cutoff", type=float, default=3800.0)
    args = parser.parse_args()
    section5 = str(args.section5.resolve())
    model, images = energy_model(section5, args.cutoff)
    print("python", platform.python_version(), "numpy", np.__version__, "scipy", scipy.__version__)
    point = model.fit(images)
    print("cutoff", args.cutoff, "representatives", images.shape[1])
    log_rho = np.linspace(-0.12, 0.12, 49)

    shear_sets = {"zero shears": np.zeros(4), "shears of the minimum": point[7:]}
    items = [
        (section5, args.cutoff, tuple(np.r_[point[:7] + RAY * t, shears].tolist()))
        for shears in shear_sets.values()
        for t in log_rho
    ]
    sampled = np.array(ordered_map(energy, items, min_items=2)).reshape(len(shear_sets), len(log_rho))
    energies = dict(zip(shear_sets, sampled, strict=True))

    def fit(label: str, powers: tuple[float, ...]) -> tuple[np.ndarray, float]:
        values = energies[label]
        basis = np.column_stack([np.exp(-power * log_rho) for power in powers])
        weight = np.exp(21 * log_rho)
        solution, *_ = np.linalg.lstsq(basis * weight[:, None], values * weight, rcond=None)
        return solution, float(np.max(np.abs((basis @ solution - values) / values)))

    x, y, u, v, f, w, z = model.L_REF * np.exp(point[:7])
    d_x, d_y, d_w = point[7:10]
    q, flux = model.Q, 8 * model.Q / (u * v * f * z)
    r_1, r_2 = q * model.N1 / (x * v * w * z), q * model.N2 / (y * u * w * z)
    r_3 = q * model.G_EFF / (x * y * f * z)
    weyl = np.exp(-point[:7].sum()) / model.D_REF
    casimir = model.casimir(np.r_[point[:7], np.zeros(4)], images)[0] * model.D_REF
    square = (model.N_T * f / (x * y) - flux) ** 2 / 4
    formulas = weyl * np.array(
        [square + 2 * q / (3 * z * (x * u) ** 2), (r_1**2 + r_2**2) / 4 - casimir, r_3**2 / 4],
    )

    failed = False
    for label, shears in shear_sets.items():
        (a, b, c), residual = fit(label, (18, 21, 24))
        if not shears.any():
            deviation = float(np.max(np.abs(np.array([a, b, c]) / formulas - 1)))
            failed |= deviation > 1e-12
            print(f"zero-shear coefficients against the formulas: largest relative deviation {deviation:.1e}")
        ratio = a * c / b**2
        inside = WINDOW[0] < ratio < WINDOW[1]
        failed |= not inside or residual > 1e-6
        fraction = (ratio - WINDOW[0]) / (WINDOW[1] - WINDOW[0])
        print(f"{label}: ratio {ratio:.7f} window fraction {fraction:.3f} residual/V {residual:.1e} inside {inside}")
        print(f"  A {a:.7f} B {-b:.7f} C {c:.7f} (A + C)/(A - B + C) {(a + c) / (a + b + c):.1f}")
    (a, cross, b, c), residual = fit("shears of the minimum", (18, 19.5, 21, 24))
    print(f"with rho^(-39/2): ratio {a * c / b**2:.7f} residual/V {residual:.1e} coefficient {cross:.4e}")
    scale = weyl / 2
    print(f"cross terms: r_1 {-scale * r_1 * flux * d_w * d_x:.4e} r_2 {scale * r_2 * flux * d_w * d_y:.4e}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
