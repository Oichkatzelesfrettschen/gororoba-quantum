"""Extract the kappa^2 ln kappa coefficient of ln(B/A) on the outer tail of the Cataldo stiffness law.

The outer equation in the areal variable rho = r - 1 is

    u'' = [k^2 (1 + a/rho) + (mu^2 - 1/4)/rho^2 + b3/rho^3 + b4/rho^4] u,

with B/A the coefficient of the zero-energy solution phi_+ ~ rho^(1/2 + mu) over that of phi_- ~ rho^(1/2 - mu) in the
solution that decays at infinity. At k = i q the outgoing solution f and its conjugate have the Wronskian 2 i q, and the
Wronskian of phi_- and phi_+ is 2 mu, so Im(B/A) = -q / (2 mu |A|^2). The amplitude A is the dominant coefficient and
is read from W(f, phi_+) at a fixed radius rho0 with no cancellation. The analytic part of B/A in k^2 is real at
k = i q, so Im(B/A) carries the whole non-analytic part.

The ratio R(q) = |A_0|^2 / |A|^2 against the same equation with b3 = b4 = 0 removes the exact Whittaker part. With
ln(B/A) = 2 mu ln k + const + e1 k + gamma k^2 ln k + e2 k^2 + ..., R(q) - 1 = cot(pi mu) e1 q - gamma q^2 ln q +
O(q^2), and a least-squares fit returns gamma.

Usage: $PYTHON kappa2_log_extraction.py --self-test | --predict | --out FILE
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import mpmath as mp

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "gororoba_quantum") not in sys.path:
    sys.path.insert(0, str(ROOT / "gororoba_quantum"))

from parallel import ordered_map  # noqa: E402

DPS = 40
TOL_EXP = -45
C_STAR = mp.mpf(3277023) / 1000000
Q_GRID_LOG10 = (-4.0, -2.0)
Q_POINTS = 40


def mu_at(c: Any) -> Any:
    """Return mu = sqrt(V_inf + 1/4) with V_inf = (C - 4)^2 / 64 + 23/4."""
    return mp.sqrt((c - 4) ** 2 / 64 + mp.mpf(23) / 4 + mp.mpf(1) / 4)


def _shift(coeffs: list[Any], c: Any) -> list[Any]:
    """Coefficients in h of sum_k coeffs[k] (c + h)^k."""
    out = [mp.mpc(0)] * len(coeffs)
    for k, ck in enumerate(coeffs):
        if ck == 0:
            continue
        for j in range(k + 1):
            out[j] += ck * mp.binomial(k, j) * c ** (k - j)
    return out


def _taylor_step(c: Any, u0: Any, du0: Any, h: Any, pc: list[Any], qc: list[Any]) -> tuple[Any, Any]:
    """Advance rho^4 u'' = Q(rho) u from c to c + h by its Taylor series about c."""
    tol = mp.mpf(10) ** TOL_EXP
    p = _shift(pc, c)
    q = _shift(qc, c)
    us = [u0, du0]
    val = u0 + du0 * h
    dval = du0
    quiet = 0
    n = 0
    while True:
        s = sum(q[k] * us[n - k] for k in range(5) if n - k >= 0)
        s -= sum(p[k] * (n - k + 2) * (n - k + 1) * us[n - k + 2] for k in range(1, 5) if n - k + 2 >= 0)
        un2 = s / (p[0] * (n + 2) * (n + 1))
        us.append(un2)
        term = un2 * h ** (n + 2)
        dterm = (n + 2) * un2 * h ** (n + 1)
        val += term
        dval += dterm
        scale = max(abs(val), abs(h * dval))
        quiet = quiet + 1 if abs(term) < tol * scale and abs(h * dterm) < tol * scale else 0
        # u_(n+2) depends on u_(n-2) .. u_(n+1), so a run of quiet terms must exceed that width.
        if quiet >= 8:
            return val, dval
        n += 1
        if n > 4000:
            raise RuntimeError("Taylor step did not converge")


def _outer_start(kappa: Any, a: Any, v2: Any, b3: Any, b4: Any, rho: Any) -> tuple[Any, Any]:
    """Asymptotic series f = exp(-kappa rho) sum d_n rho^(sigma - n), d_0 = 1, sigma = -kappa a / 2."""
    tol = mp.mpf(10) ** TOL_EXP
    sigma = -kappa * a / 2
    d = [mp.mpc(1)]
    val = mp.mpc(0)
    dval = mp.mpc(0)
    n = 0
    quiet = 0
    last = mp.inf
    while True:
        t = d[n] * rho ** (sigma - n)
        dt = d[n] * ((sigma - n) * rho ** (sigma - n - 1) - kappa * rho ** (sigma - n))
        val += t
        dval += dt
        # A zero coefficient (d_1 = 0 at mu = 1/2, for example) must not end the three-term recurrence early.
        quiet = quiet + 1 if n > 0 and abs(t) < tol * abs(val) else 0
        if quiet >= 4:
            break
        if n > 2 and quiet == 0 and abs(t) > last:
            raise RuntimeError("asymptotic series diverged before reaching tolerance; raise rho_far")
        last = abs(t)
        n += 1
        dn = (v2 - (sigma - n + 1) * (sigma - n)) * d[n - 1]
        if n >= 2:
            dn += b3 * d[n - 2]
        if n >= 3:
            dn += b4 * d[n - 3]
        d.append(dn / (2 * kappa * n))
    e = mp.exp(-kappa * rho)
    return e * val, e * dval


def _phi_plus(mu: Any, b3: Any, b4: Any, rho: Any) -> tuple[Any, Any]:
    """Zero-energy solution rho^(1/2 + mu) (1 + c1/rho + ...): n (n - 2 mu) c_n = b3 c_(n-1) + b4 c_(n-2)."""
    tol = mp.mpf(10) ** TOL_EXP
    p = mp.mpf(1) / 2 + mu
    c = [mp.mpf(1)]
    val = mp.mpf(0)
    dval = mp.mpf(0)
    n = 0
    quiet = 0
    while True:
        t = c[n] * rho ** (p - n)
        val += t
        dval += c[n] * (p - n) * rho ** (p - n - 1)
        # With b3 = 0 every odd coefficient is zero, so one small term does not end the series.
        quiet = quiet + 1 if abs(t) < tol * abs(val) else 0
        if quiet >= 4:
            return val, dval
        n += 1
        cn = b3 * c[n - 1] + (b4 * c[n - 2] if n >= 2 else 0)
        c.append(cn / (n * (n - 2 * mu)))
        if n > 4000:
            raise RuntimeError("zero-energy series did not converge")


def amplitude_sq(q: Any, mu: Any, a: Any, b3: Any, b4: Any, rho0: Any = 5) -> Any:
    """|A|^2 of the outgoing solution at k = i q, read at rho0."""
    kappa = mp.mpc(0, q)
    v2 = mu**2 - mp.mpf(1) / 4
    rho = mp.mpf(60) / q
    f, df = _outer_start(kappa, a, v2, b3, b4, rho)
    pc = [0, 0, 0, 0, 1]
    qc = [b4, b3, v2, kappa**2 * a, kappa**2]
    while rho > rho0:
        h = -min(rho * mp.mpf("0.4"), mp.mpf(4) / q, rho - rho0)
        f, df = _taylor_step(rho, f, df, h, pc, qc)
        rho += h
    phi, dphi = _phi_plus(mu, b3, b4, rho)
    amp = (f * dphi - df * phi) / (2 * mu)
    return abs(amp) ** 2


def whittaker_im(q: Any, mu: Any, a: Any) -> Any:
    """Im of the exact Whittaker ratio Gamma(-2mu)/Gamma(2mu) Gamma(1/2+mu-l)/Gamma(1/2-mu-l) (2k)^(2mu), k = i q."""
    kappa = mp.mpc(0, q)
    lam = -a * kappa / 2
    r = mp.gamma(-2 * mu) / mp.gamma(2 * mu) * mp.gamma(mp.mpf(1) / 2 + mu - lam) / mp.gamma(mp.mpf(1) / 2 - mu - lam)
    return mp.im(r * (2 * kappa) ** (2 * mu))


def q_grid(lo: float, hi: float, n: int) -> list[Any]:
    return [mp.mpf(10) ** (mp.mpf(lo) + (mp.mpf(hi) - lo) * i / (n - 1)) for i in range(n)]


BASES = {
    "full9": ["q", "q2L", "q2", "q3L", "q3", "q4L2", "q4L", "q4", "qmix"],
    "full8": ["q", "q2L", "q2", "q3L", "q3", "q4L2", "q4L", "q4"],
    "short6": ["q", "q2L", "q2", "q3L", "q3", "q4"],
}


def _basis(name: str, q: Any, mu: Any) -> Any:
    lq = mp.log(q)
    table = {
        "qmix": q ** (2 * mu + 2),
        "q": q,
        "q2L": q**2 * lq,
        "q2": q**2,
        "q3L": q**3 * lq,
        "q3": q**3,
        "q4L2": q**4 * lq**2,
        "q4L": q**4 * lq,
        "q4": q**4,
    }
    return table[name]


def fit(qs: list[Any], rs: list[Any], basis: list[str], mu: Any) -> dict[str, Any]:
    mat = mp.matrix(len(qs), len(basis))
    rhs = mp.matrix(len(qs), 1)
    for i, (q, r) in enumerate(zip(qs, rs, strict=True)):
        for j, name in enumerate(basis):
            mat[i, j] = _basis(name, q, mu)
        rhs[i] = r - 1
    sol, res = mp.qr_solve(mat, rhs)
    return {"coef": {name: sol[j] for j, name in enumerate(basis)}, "residual": res}


def predictions(mu: Any) -> dict[str, Any]:
    return {
        "b4": -1 / (2 * mu * (mu**2 - 1)),
        "ab3": -2 / (mu * (4 * mu**2 - 1)),
        "b3sq_K3": 3 / (2 * mu * (mu**2 - 1) * (4 * mu**2 - 1)),
        "b3sq_K1p2mu2": (1 + 2 * mu**2) / (2 * mu * (mu**2 - 1) * (4 * mu**2 - 1)),
    }


CASES = [
    # name, a, b3, b4
    ("b4_control", 0, 0, 1),
    ("b3_plus", 0, 1, 0),
    ("b3_minus", 0, -1, 0),
    ("coulomb_b3_plus", mp.mpf(4) / 3, 1, 0),
    ("coulomb_b3_minus", mp.mpf(4) / 3, -1, 0),
]


def ratio_item(item: tuple[Any, Any, Any, Any, Any]) -> Any:
    """R(q) = |A_0|^2 / |A|^2 for one (mu, a, b3, b4, q); a spawned worker sets its own working precision."""
    mu, a, b3, b4, q = item
    mp.mp.dps = DPS
    return amplitude_sq(q, mu, a, 0, 0) / amplitude_sq(q, mu, a, b3, b4)


def run_case(mu: Any, rs: list[Any], qs: list[Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for bname, basis in BASES.items():
        for lo in (-4.0, -3.5):
            sel = [(q, r) for q, r in zip(qs, rs, strict=True) if q >= mp.mpf(10) ** lo]
            fr = fit([s[0] for s in sel], [s[1] for s in sel], basis, mu)
            out[f"{bname}_from_1e{lo:g}"] = {
                "gamma": -fr["coef"]["q2L"],
                "c_q": fr["coef"]["q"],
                "residual": fr["residual"],
            }
    return out


def self_test() -> None:
    """Control 0: with b3 = b4 = 0, Im(B/A) from the Wronskian amplitude equals the exact Whittaker Im(B/A) times a
    real factor analytic in k^2 (from reading A at rho0), so the fit of got/want - 1 has zero q and q^2 ln q terms.

    The mixing of that factor with the non-analytic part leaves terms of relative order q^(2 mu + 2), q^(2 mu + 3)
    (a != 0) and q^(2 mu + 4); the basis carries the first, and the thresholds sit above the rest (6.8e-10 on c_q2L at
    mu = 1.7, a = 4/3), seven orders below the smallest predicted gamma. A solver error moves these coefficients at
    order one."""
    mp.mp.dps = DPS
    qs = q_grid(-4.0, -2.0, 14)
    basis = ["q", "q2L", "q2", "q4", "q6", "q8", "qmix"]
    for mu in (mu_at(C_STAR), mp.mpf("1.7")):
        for a in (mp.mpf(0), mp.mpf(4) / 3):
            ratios = [-q / (2 * mu * amplitude_sq(q, mu, a, 0, 0)) / whittaker_im(q, mu, a) for q in qs]
            mat = mp.matrix(len(qs), len(basis))
            rhs = mp.matrix(len(qs), 1)
            for i, q in enumerate(qs):
                lq = mp.log(q)
                row = {
                    "q": q,
                    "q2L": q**2 * lq,
                    "q2": q**2,
                    "q4": q**4,
                    "q6": q**6,
                    "q8": q**8,
                    "qmix": q ** (2 * mu + 2),
                }
                for j, name in enumerate(basis):
                    mat[i, j] = row[name]
                rhs[i] = ratios[i] - 1
            sol, res = mp.qr_solve(mat, rhs)
            if abs(sol[0]) > mp.mpf("1e-12") or abs(sol[1]) > mp.mpf("1e-9") or res > mp.mpf("1e-16"):
                raise SystemExit(
                    f"self-test failed: mu={mp.nstr(mu, 8)} a={mp.nstr(a, 5)} c_q={mp.nstr(sol[0], 5)}"
                    f" c_q2L={mp.nstr(sol[1], 5)} residual={mp.nstr(res, 5)}"
                )
            print(
                f"control mu={mp.nstr(mu, 8)} a={mp.nstr(a, 5)}: c_q={mp.nstr(sol[0], 3)}"
                f" c_q2L={mp.nstr(sol[1], 3)} c_q2={mp.nstr(sol[2], 6)} residual={mp.nstr(res, 3)}"
            )
    print("self-test: Im(B/A) equals the exact Whittaker value times an even analytic factor at 4 settings")


def _s(x: Any) -> str:
    return mp.nstr(x, 12)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--predict", action="store_true")
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    mp.mp.dps = DPS
    mus = {"c_star": mu_at(C_STAR), "mu_1.7": mp.mpf("1.7")}
    if args.self_test:
        self_test()
        return 0
    if args.predict:
        print(
            json.dumps(
                {k: {n: _s(v) for n, v in predictions(m).items()} | {"mu": _s(m)} for k, m in mus.items()}, indent=2
            )
        )
        return 0
    if not args.out:
        ap.error("--out FILE, --predict or --self-test")
    qs = q_grid(*Q_GRID_LOG10, Q_POINTS)
    record: dict[str, Any] = {"dps": DPS, "q_grid_log10": list(Q_GRID_LOG10), "q_points": Q_POINTS, "results": {}}
    keys = [(key, name) for key in mus for name, *_ in CASES]
    items = [(mus[key], mp.mpf(a), mp.mpf(b3), mp.mpf(b4), q) for key in mus for _, a, b3, b4 in CASES for q in qs]
    flat = ordered_map(ratio_item, items, min_items=1)
    ratios = {kn: flat[i * len(qs) : (i + 1) * len(qs)] for i, kn in enumerate(keys)}
    for key, mu in mus.items():
        record["results"][key] = {"mu": _s(mu), "predictions": {n: _s(v) for n, v in predictions(mu).items()}}
        for name, *_ in CASES:
            res = run_case(mu, ratios[(key, name)], qs)
            record["results"][key][name] = {f: {k: _s(v) for k, v in d.items()} for f, d in res.items()}
            print(key, name, _s(res["full9_from_1e-4"]["gamma"]), flush=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
