"""Numerical search for a partner b with (a, b) a zero divisor of A_6, for fixed pure unit a. No proof, floats only.

Usage: partner_search.py
Minimizes the smallest singular value of L_(a, b) over unit b orthogonal to e_0 and a. Starting points are fixed.
"""

import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from cd_core import cd_sign  # noqa: E402
from parallel import ordered_map  # noqa: E402


def tensor():
    e = np.zeros((64, 64, 64))
    for i in range(64):
        for j in range(64):
            e[i, i ^ j, j] = cd_sign(64, i, j)
    return e


def fixed(base):
    """A pure unit vector of A_5 with fixed coordinates."""
    v = np.array([0.0] + [pow(base, 40 + i, 10007) / 10007 - 0.5 for i in range(1, 32)])
    return v / np.linalg.norm(v)


def search(item):
    label, a = item
    e, best = tensor(), (9.0, [0.0])

    def project(v):
        w = np.concatenate([[0.0], v])
        w -= a * (a @ w)
        return w, float(np.linalg.norm(w))

    def objective(v):
        w, length = project(v)
        b = w / length
        u, s, vt = np.linalg.svd(np.tensordot(np.concatenate([a, b]), e, 1))
        g = np.einsum("i,kij,j->k", u[:, -1], e, vt[-1])[32:]
        g = (g - b * (b @ g)) / length
        g -= a * (a @ g)
        return s[-1] ** 2, 2 * s[-1] * g[1:]

    for base in (7, 11, 13):
        r = minimize(
            objective,
            fixed(base)[1:],
            jac=True,
            method="L-BFGS-B",
            options={"maxiter": 400, "ftol": 0.0, "gtol": 1e-13},
        )
        w, length = project(r.x)
        s = np.linalg.svd(np.tensordot(np.concatenate([a, w / length]), e, 1), compute_uv=False)
        if s[-1] < best[0]:
            best = (float(s[-1]), [float(x) for x in s[-5:]])
        if best[0] < 1e-7:
            break
    return f"{label}: smallest singular values {' '.join(f'{x:.1e}' for x in best[1])}"


def main():
    w, u = np.zeros(32), np.eye(32)[16]
    w[[1, 2, 12, 25]] = 0.5
    items = [(f"cos t w + sin t u, t = {t}", np.cos(t) * w + np.sin(t) * u) for t in (0.3, 0.8, 1.2, 1.4)]
    items += [(f"fixed({b})", fixed(b)) for b in (3, 5, 17, 19, 23, 29)]
    for line in ordered_map(search, items):
        print(line)


if __name__ == "__main__":
    main()
