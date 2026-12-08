"""Contracts for scripts/cataldo_threshold_hypotheses.py: the mismatch quantity at a regular root, and the record."""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

import cataldo_threshold_hypotheses as cth
import pytest

EVIDENCE = Path(__file__).resolve().parents[2] / "docs/evidence/cataldo-stability-continuation"
RECORD = EVIDENCE / "threshold-hypotheses.json"
CONTINUATION = EVIDENCE / "continuation.json"


def test_stencils_return_the_derivative_of_a_quadratic() -> None:
    # Forward Richardson on 0, h, 2h cancels the O(h) term and central Richardson the O(delta^2) term, so both are
    # exact on a quadratic; a pairing or coefficient error in either changes the value.
    def d(s: float) -> float:
        return 0.3 - 2.0 * s + 5.0 * s * s

    h = 1e-2
    fwd = cth._forward_richardson({0.0: d(0.0), h: d(h), 2 * h: d(2 * h)}, h)
    cent = [cth._central(d(k * h), d(-k * h), k * h) for k in (1, 2, 4)]
    rich = cth._richardson_pairs(cent)
    if abs(fwd + 2.0) > 1e-12 or any(abs(r + 2.0) > 1e-12 for r in rich):
        raise AssertionError(f"stencils miss the derivative -2: forward {fwd}, central {rich}")


@pytest.mark.audit
def test_implicit_slope_matches_solved_roots_at_a_regular_point() -> None:
    # At the real growing root of C = 16/5 on a short outer radius, -(dD/dC) / (dD/ds^2) must equal the slope of the
    # roots themselves; a sign error in D, a wrong stencil or a non-analytic normalization breaks the equality.
    l_out, c0, delta, h = 200.0, Fraction(16, 5), Fraction(1, 10**3), 1e-3
    root = cth.mismatch((str(c0), l_out, cth.Y0, (), complex(0.0204, 0.0)))["root"]
    at = cth.mismatch((str(c0), l_out, cth.Y0, (root - h, root + h), None))
    ds2 = (at["d"][1] - at["d"][0]) / (2 * h)
    plus = cth.mismatch((str(c0 + delta), l_out, cth.Y0, (root,), complex(root, 0.0)))
    minus = cth.mismatch((str(c0 - delta), l_out, cth.Y0, (root,), complex(root, 0.0)))
    dc = (plus["d"][0] - minus["d"][0]) / (2 * float(delta))
    direct = (plus["root"] - minus["root"]) / (2 * float(delta))
    implicit = -dc / ds2
    if abs(implicit - direct) > 1e-4 * abs(direct) or at["max_abs_imag_d"] != 0.0:
        raise AssertionError(f"implicit slope {implicit} against direct {direct}; D imag {at['max_abs_imag_d']}")


def test_mismatch_vanishes_at_the_retained_root() -> None:
    # The pull-request counterpart of the audit test above: on the discretization of the retained real root at
    # C = 16/5 (continuation.json, threshold.real_mode_link, l_out = 200), D changes sign across that root and its
    # secant zero lands on it, so D has the zeros of W.
    real_root = json.loads(CONTINUATION.read_text())["threshold"]["real_mode_link"]["real_root"][0]
    lo, hi = real_root - 2e-4, real_root + 2e-4
    ev = cth.mismatch(("16/5", 200.0, cth.Y0, (lo, hi), None))
    d_lo, d_hi = ev["d"][0], ev["d"][1]
    zero = lo - d_lo * (hi - lo) / (d_hi - d_lo)
    if d_lo * d_hi >= 0 or abs(zero - real_root) > 1e-6 or ev["max_abs_imag_d"] != 0.0:
        raise AssertionError(f"D does not vanish at the root: {ev}")


def test_record_holds_the_predicted_values() -> None:
    rec = json.loads(RECORD.read_text())
    if rec["control"]["relative_mismatch"] > 1e-3:
        raise AssertionError(f"control: {rec['control']}")
    for t in rec["threshold"]:
        if abs(t["implicit_slope"] + 0.2645) > 0.003 or t["dd_ds2"]["relative_spread"] > 1e-3:
            raise AssertionError(f"threshold partials: {t}")
        if t["dd_dc"]["relative_spread"] > 1e-3:
            raise AssertionError(f"threshold partials: {t}")
    fins = [n["finite_part"] for n in rec["threshold_norm"]]
    if not all(-4.090 <= f <= -4.076 for f in fins) or max(fins) - min(fins) > 1e-3:
        raise AssertionError(f"threshold-mode finite parts: {fins}")
