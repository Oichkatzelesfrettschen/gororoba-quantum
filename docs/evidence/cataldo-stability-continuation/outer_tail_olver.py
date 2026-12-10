"""Rigorous Liouville-Green (Olver) bound on the decaying outer solution of the even radial equation (python-flint).

In the areal variable rho = r - 1 the even equation is u'' = (kappa^2 (1 + a / rho) + V_r) u, with kappa^2 = s^2 / 3,
a = 4/3 and V_r the exact rational potential of outer_potential_exact.py. Split it as f + g with the Langer choice
f = kappa^2 (1 + a / rho) + mu^2 / rho^2, mu^2 = V_inf + 1/4, and g = delta V - 1 / (4 rho^2). For Re(s) > 0 the value f
lies in the open cone spanned by kappa^2 and the positive reals, so f^(1/2) has positive real part on the whole ray
and xi = int f^(1/2) d rho has nondecreasing real part. With W = f^(1/4) w and w = f^(-1/4) exp(-xi) (1 + h), the
equation becomes h_xi,xi - 2 h_xi = psi (1 + h), psi d xi = F'(rho) d rho, and its decaying solution solves
h(xi) = int_xi^inf (1/2)(1 - exp(2 (xi - tau))) psi (1 + h) d tau. The kernel has modulus at most 1 when
Re(tau - xi) >= 0, so Picard iteration gives |h|, |f^(-1/2) h'| <= exp(V) - 1 with V = int_rho^inf |F'| d rho and
F' = f^(-1/4) (f^(-1/4))'' - g f^(-1/2) (the real-variable theorem is DLMF 2.7.20-2.7.25, which halves V; the complex
ray costs that factor). The script encloses V from rho_out to infinity, uniformly over the boundary of the count
rectangle of even_root_count.py and over C in [3.2, 10], by adaptive ball arithmetic in t = 1 / rho.

Usage: $PYTHON outer_tail_olver.py --self-test | --out FILE
"""

from __future__ import annotations

import argparse
import heapq
import json
import math
import sys
from pathlib import Path
from typing import Any

import flint
import mpmath as mp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import outer_potential_exact as ope  # noqa: E402

cws = ope.cws
flint.ctx.prec = 128
A_COULOMB = flint.arb(4) / 3
DELTA = 7e-4  # even_root_count.DELTA
DELTA_LO, DELTA_HI = ope.outward("7/10000")  # the left edge Re s = 7/10000 lies inside [DELTA_LO, DELTA_HI]
S_RE, S_IM = 2.0, 3.0  # even_root_count.S_RE, S_IM
L_OUTS: tuple[int, ...] = (2000, 10000, 400)  # the two useful bounds first; 400 is the costliest
C_BOXES = 8
TOL_T = 0.02
TOL_S = 0.05
MAX_PIECES = 6000
MAX_ROUNDS = 14
MIN_SEG = 1e-12


def rho_out_floor(l_out: int) -> int:
    """The largest integer rho with l(1 + rho) <= l_out.

    l(r) = sqrt((r - 1)(r + 1/3)) + (1/3) arccosh((3 r - 1) / 2) is the proper distance from the throat."""
    mp.mp.dps = 40

    def ell(r: Any) -> Any:
        return mp.sqrt((r - 1) * (r + mp.mpf(1) / 3)) + mp.acosh((3 * r - 1) / 2) / 3

    r = mp.findroot(lambda x: ell(x) - l_out, l_out)
    return int(mp.floor(r - 1))


def _terms(num: list[Any], den: list[Any], t: Any, c: Any) -> Any:
    return ope.poly_ball(num, t, c) / ope.poly_ball(den, t, c)


def integrand(t: Any, k2: Any, c: Any, num: list[Any], den: list[Any], a: Any = A_COULOMB) -> Any:
    """|F'(1/t)| / t^2 as a ball.

    It equals |f|^(-5/2) |(5/16) t^2 (k2 a + 2 mu^2 t)^2 - (1/4) t (2 k2 a + 6 mu^2 t) f - (t D - 1/4) f^2|.

    D = rho^3 delta V as a rational function of t; the modulus needs no branch of f^(1/2)."""
    mu2 = (c * c - 8 * c + 384) / 64 + flint.arb(1) / 4
    f = k2 * (1 + a * t) + mu2 * t * t
    p1 = k2 * a + 2 * mu2 * t
    p2 = 2 * k2 * a + 6 * mu2 * t
    d = _terms(num, den, t, c) if num else flint.arb(0)
    inner = flint.arb(5) / 16 * t * t * p1 * p1 - t * p2 * f / 4 - (t * d - flint.arb(1) / 4) * f * f
    af = abs(f)
    if af.contains(0) or not af.is_finite():
        return flint.arb("inf")
    return abs(inner) / (af * af * af.sqrt())


def _sbox(lo: complex, hi: complex) -> Any:
    """The axis-parallel segment from lo to hi as a complex ball, from exact float endpoints."""
    re = flint.arb(lo.real).union(flint.arb(hi.real))
    im = flint.arb(lo.imag).union(flint.arb(hi.imag))
    return flint.acb(re, im)


def variation(item: tuple[Any, ...]) -> dict[str, Any]:
    """Upper bound of V = int_0^t_out |F'(1/t)| / t^2 dt over an s segment and a C box (rigorous), the same with s and
    C at
    the box centers (rigorous for that point), and a midpoint estimate."""
    s_lo, s_hi, c_lo, c_hi, t_out, num, den, a_num = item
    a = flint.arb(a_num[0]) / a_num[1]
    sb = _sbox(s_lo, s_hi)
    sm = flint.acb((s_lo.real + s_hi.real) / 2, (s_lo.imag + s_hi.imag) / 2)
    k2b, k2m = sb * sb / 3, sm * sm / 3
    cb, cm = ope.ball(c_lo, c_hi), flint.arb((c_lo + c_hi) / 2)

    def piece(t0: float, t1: float) -> tuple[float, float, float, float, float]:
        tb = ope.ball(t0, t1)
        w = flint.arb(t1) - flint.arb(t0)
        ub = ope.up(w * integrand(tb, k2b, cb, num, den, a))
        us = ope.up(w * integrand(tb, k2b, cm, num, den, a))
        uc = ope.up(w * integrand(tb, k2m, cb, num, den, a))
        up = ope.up(w * integrand(tb, k2m, cm, num, den, a))
        est = (t1 - t0) * float(integrand(flint.arb((t0 + t1) / 2), k2m, cm, num, den, a).mid())
        return ub, us, uc, up, est

    n0 = 64
    pieces = []
    for i in range(n0):
        t0, t1 = t_out * i / n0, t_out * (i + 1) / n0
        vals = piece(t0, t1)
        pieces.append((-(vals[3] - vals[4]), t0, t1, *vals))
    heapq.heapify(pieces)
    tot = [sum(p[k] for p in pieces) for k in (3, 4, 5, 6, 7)]
    while len(pieces) < MAX_PIECES and tot[3] > (1 + TOL_T) * tot[4]:
        _, t0, t1, *_rest = heapq.heappop(pieces)
        tm = (t0 + t1) / 2
        for lo_, hi_ in ((t0, tm), (tm, t1)):
            vals = piece(lo_, hi_)
            heapq.heappush(pieces, (-(vals[3] - vals[4]), lo_, hi_, *vals))
        tot = [sum(p[k] for p in pieces) for k in (3, 4, 5, 6, 7)]
    upper_box = flint.arb(0)
    for p in pieces:
        upper_box += flint.arb(p[3])
    return {
        "upper_box": ope.up(upper_box),
        "upper_s_box": tot[1],
        "upper_c_box": tot[2],
        "upper_point": tot[3],
        "estimate": tot[4],
        "pieces": len(pieces),
        "capped": len(pieces) >= MAX_PIECES,
    }


def split_s(a: complex, b: complex) -> list[tuple[complex, complex]]:
    """Halves of the s rectangle with corners a and b, cut across its longer side; each half keeps the full interval of
    the other side, so the two half rectangles tile the parent rectangle exactly (a left-edge box keeps its real bracket
    around Re s = 7/10000). The invariant is on the exact rectangles: each _sbox ball contains its rectangle, and the
    padding of the parent ball beyond its rectangle is not carried to the halves."""
    if abs(b.imag - a.imag) >= abs(b.real - a.real):
        m = (a.imag + b.imag) / 2
        return [(a, complex(b.real, m)), (complex(a.real, m), b)]
    m = (a.real + b.real) / 2
    return [(a, complex(m, b.imag)), (complex(m, a.imag), b)]


def edges() -> dict[str, list[tuple[complex, complex]]]:
    """Initial segments of the upper half of the count rectangle boundary; the lower half is its conjugate, where |F'|
    takes the same values."""
    ims = [0.0] + [1e-5 * (S_IM / 1e-5) ** (k / 72) for k in range(73)]
    left = [(complex(DELTA_LO, a), complex(DELTA_HI, b)) for a, b in zip(ims[:-1], ims[1:], strict=True)]
    res = [DELTA_LO + (S_RE - DELTA_LO) * k / 8 for k in range(9)]
    top = [(complex(a, S_IM), complex(b, S_IM)) for a, b in zip(res[:-1], res[1:], strict=True)]
    imr = [S_IM * k / 8 for k in range(9)]
    right = [(complex(S_RE, a), complex(S_RE, b)) for a, b in zip(imr[:-1], imr[1:], strict=True)]
    return {"left": left, "top": top, "right": right}


def enclose(l_out: int, num: list[Any], den: list[Any], c_lo: float, c_hi: float) -> dict[str, Any]:
    rho_out = rho_out_floor(l_out)
    t_out = ope.up(flint.arb(1) / rho_out)  # a float at or above 1 / rho_out, so [0, t_out] covers [rho_out, inf)
    cb = [(c_lo + (c_hi - c_lo) * k / C_BOXES, c_lo + (c_hi - c_lo) * (k + 1) / C_BOXES) for k in range(C_BOXES)]
    out: dict[str, Any] = {"l_out": l_out, "rho_out": rho_out, "edges": {}}
    for name, segs in edges().items():
        work = [(a, b, c0, c1) for a, b in segs for c0, c1 in cb]
        done: list[tuple[tuple[Any, ...], dict[str, Any]]] = []
        rounds = 0
        while work and rounds < MAX_ROUNDS:
            rounds += 1
            res = cws.ordered_map(variation, [(a, b, c0, c1, t_out, num, den, (4, 3)) for a, b, c0, c1 in work])
            nxt = []
            for key, r in zip(work, res, strict=True):
                a, b, c0, c1 = key
                if r["upper_box"] <= (1 + TOL_S) * r["upper_point"] or abs(b - a) <= MIN_SEG:
                    done.append((key, r))
                    continue
                # Split the dimension whose box inflates the bound: s alone, C alone, or both.
                s_parts = split_s(a, b) if r["upper_s_box"] > (1 + TOL_S / 2) * r["upper_point"] else [(a, b)]
                c_parts = (
                    [(c0, (c0 + c1) / 2), ((c0 + c1) / 2, c1)]
                    if r["upper_c_box"] > (1 + TOL_S / 2) * r["upper_point"]
                    else [(c0, c1)]
                )
                if len(s_parts) == len(c_parts) == 1:
                    s_parts = split_s(a, b)
                    c_parts = [(c0, (c0 + c1) / 2), ((c0 + c1) / 2, c1)]
                nxt += [(sa, sb, ca, cb) for sa, sb in s_parts for ca, cb in c_parts]
            work = nxt
        refined_complete = not work
        if work:  # keep the last bounds of unfinished boxes: still rigorous, only looser
            res = cws.ordered_map(variation, [(a, b, c0, c1, t_out, num, den, (4, 3)) for a, b, c0, c1 in work])
            done += list(zip(work, res, strict=True))
        worst_key, worst = max(done, key=lambda kr: kr[1]["upper_box"])
        best_est = max(r["estimate"] for _, r in done)
        capped = sum(1 for _, r in done if r["capped"])
        out["edges"][name] = {
            "V_upper": worst["upper_box"],
            "V_upper_at_s": [str(worst_key[0]), str(worst_key[1])],
            "V_upper_at_C": [worst_key[2], worst_key[3]],
            "V_estimate_max": best_est,
            "boxes": len(done),
            "refinement_complete": refined_complete,
            "capped_boxes": capped,
            "rounds": rounds,
        }
        print(f"l_out {l_out} {name}: V <= {worst['upper_box']:.6g} ({len(done)} boxes)", file=sys.stderr, flush=True)
    v = max(e["V_upper"] for e in out["edges"].values())
    out["V_upper"] = v
    out["epsilon_bound"] = ope.up(flint.arb(v).exp() - 1)
    return out


def bessel_epsilon(kappa: complex, mu: float, rho: float) -> float:
    """Exact |h| at rho for f = kappa^2 + mu^2 / rho^2, g = -1/(4 rho^2): w = sqrt(rho) K_mu(kappa rho), normalized by
    its limit sqrt(pi / 2) against f^(-1/4) exp(-xi), xi = sqrt(kappa^2 rho^2 + mu^2) - mu asinh(mu / (kappa rho))."""
    mp.mp.dps = 40
    k, m, r = mp.mpc(kappa), mp.mpf(mu), mp.mpf(rho)

    def xi(x: Any) -> Any:
        return mp.sqrt(k * k * x * x + m * m) - m * mp.asinh(m / (k * x))

    f = k * k + m * m / (r * r)
    dxi = mp.diff(xi, r)
    ope.require(abs(dxi - mp.sqrt(f)) < mp.mpf(10) ** -25 * abs(mp.sqrt(f)), f"xi branch at kappa {kappa}")
    ratio = mp.sqrt(r) * mp.besselk(m, k * r) * f ** mp.mpf(0.25) * mp.exp(xi(r)) / mp.sqrt(mp.pi / 2)
    return float(abs(ratio - 1))


def _bessel_row(item: tuple[complex, int]) -> dict[str, Any]:
    kappa, rho = item
    c = 4.0
    mu = math.sqrt((c * c - 8 * c + 384) / 64 + 0.25)
    s = complex(kappa) * math.sqrt(3)
    v = variation((s, s, c, c, ope.up(flint.arb(1) / rho), [], [(0, 0, 1, 1)], (0, 1)))["upper_box"]
    return {"kappa": complex(kappa), "rho": rho, "V": v, "eps": bessel_epsilon(complex(kappa), mu, rho)}


def self_test() -> None:
    """Bessel control at mu(C = 4) = sqrt(6 + 1/4) with a = 0 and delta V = 0: the exact error lies under the bound at
    real and complex kappa, and the bound with V / 20 fails at one point at least, so the control can fail."""
    kappas = (1e-3, complex(4e-4, 1.2e-3), complex(4e-4, 3e-3), complex(0.01, 0.1), complex(1, 2))
    rows = cws.ordered_map(_bessel_row, [(k, r) for k in kappas for r in (390, 1990)], min_items=1)
    weak_fail = False
    for row in rows:
        bound = math.expm1(row["V"])
        ope.require(row["eps"] <= bound, f"bound violated: {row}")
        weak_fail = weak_fail or row["eps"] > math.expm1(row["V"] / 20)
        print(f"kappa {row['kappa']} rho {row['rho']}: |h| {row['eps']:.3e} <= {bound:.3e} (V {row['V']:.4g})")
    ope.require(weak_fail, "the V/20 bound never fails: the control does not discriminate")
    # Coverage of a split: a point on the exact left edge Re s = 7/10000 stays inside one half of every split box,
    # through three generations; the complex-midpoint split it replaced drops 7/10000 + 7.5e-6 i at the first.
    edge = flint.arb(7) / 10000
    boxes = [(complex(DELTA_LO, 0.0), complex(DELTA_HI, 1e-5))]
    for _ in range(3):
        boxes = [half for a, b in boxes for half in split_s(a, b)]
    for im in (7.5e-6, 2.5e-6, 1e-5 / 3, 9.99e-6):
        p = flint.acb(edge, flint.arb(im))
        ope.require(any(_sbox(a, b).contains(p) for a, b in boxes), f"split drops 7/10000 + {im} i")
    # The halves tile the parent rectangle on every edge shape: their corner intervals meet and span the parent's.
    for a, b in (
        (complex(DELTA_LO, 0.0), complex(DELTA_HI, 1e-5)),
        (complex(0.25, S_IM), complex(0.5, S_IM)),
        (complex(S_RE, 0.0), complex(S_RE, 0.375)),
    ):
        (a1, b1), (a2, b2) = split_s(a, b)
        cut_im = b1.real == b.real and a2.real == a.real and b1.imag == a2.imag
        cut_re = b1.imag == b.imag and a2.imag == a.imag and b1.real == a2.real
        ope.require(a1 == a and b2 == b and (cut_im or cut_re), f"halves do not tile the rectangle {a}, {b}")
    print("self-test ok")


def build(out: Path | None = None) -> dict[str, Any]:
    """Every bound in L_OUTS order; with out, the record is rewritten after each bound so a finished bound survives."""
    rec_in = json.loads((HERE / "outer-potential-exact.json").read_text())
    num, den = rec_in["remainder_t"]["num"], rec_in["remainder_t"]["den"]
    c_lo, c_hi = ope.c_bounds()
    rec: dict[str, Any] = {
        "delta": DELTA,
        "rectangle": [DELTA, S_RE, -S_IM, S_IM],
        "C_range": list(ope.C_RANGE),
        "bounds": [],
        "statement": (
            "|h|, |f^(-1/2) h'| <= exp(V_upper) - 1 for rho >= rho_out, every s on the boundary, every C in range"
        ),
    }
    for l_out in L_OUTS:
        rec["bounds"].append(enclose(l_out, num, den, c_lo, c_hi))
        if out is not None:
            out.write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n")
    return rec


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    ope.require(args.out is not None, "--out FILE or --self-test")
    rec = build(args.out)
    print(
        json.dumps(
            [{k: b[k] for k in ("l_out", "rho_out", "V_upper", "epsilon_bound")} for b in rec["bounds"]], indent=2
        )
    )


if __name__ == "__main__":
    main()
