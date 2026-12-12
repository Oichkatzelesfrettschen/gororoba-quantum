"""Identity-stable record of the bounded mode search of scripts/cataldo_wormhole_stability.py, shooting aside.

Claim. docs/evidence/cataldo-wormhole/stability-verdicts.json holds the following:

- the verdict that the pinned search computes for each search row and closure probe, with the eigenvalue that decides
  it, as decimal strings;
- the two controls: the Gonzalez-Guzman-Sarbach growth time with its master equation checked symbolically, and the
  Bronnikov-Lipatova-Novikov-Shatskiy cases with their mutant;
- the collocation cross-check and the background checks.

The declared response model and the claim bound are those of the pinned script, which keeps its bytes; this record
adds no stability statement to them. The shooting replay of the pinned script, and its retained record
docs/evidence/cataldo-stability-shooting/shooting.json, lie outside this record.

Arithmetic. The spectra are IEEE double: the dense eigenvalues of the pinned finite-difference operator at the coarse
and the fine grid of each map scale. Between numeric identities (BLAS kernel, CPU dispatch) the same eigenvalue moves
by about 1e-10 relative; between the four discretizations it moves by about 1e-5. Two rules keep the bytes on the
second scale:

- Verdict margin. classify() transcribes the decision of the pinned _search_row from the four spectra, keeping the
  pinned search's four fastest complex candidates per scale. At the nominal thresholds it must return the pinned
  verdict. Eight thresholds decide it: the convergence match at each map scale, the complex-pair cut, the grid
  agreement, the pair match, the growth floor, the count cut and the ill-posed ratio. classify() runs at every one of
  the 3^8 combinations in which each threshold takes its nominal value or that value multiplied or divided by MARGIN.
  The row is written only when every combination returns the nominal verdict and the same deciding eigenvalue.
- Value strings. A value is written at the most significant figures, up to MAX_FIGURES, at which every one of its
  discretizations rounds alike (four for an eigenvalue, two map scales for a resolution ratio, one collocation grid):
  half-even, from the exact binary value, with the exponent of the rounded value. It is
  written only when each lies farther than EDGE, relative, from both ends of its rounding interval at every figure
  count from 1 to MAX_FIGURES.

- Headroom. The grid samples three levels of each threshold; headroom() covers the whole band. Every quantity the
  decision reads must lie outside its threshold's band, widened by the move that a relative eigenvalue drift of
  DRIFT = 1e-9 would cause; the measured drift of converged eigenvalues above 1e-6 between identities is at most
  5.8e-11. The largest real part of each of the four spectra clears the floor band. Orderings and pair matches are
  checked over the loose set of each scale, the fine-grid values that converge at some threshold of the band, which
  holds every converged set the decision can read: adjacent growing values, adjacent complex candidates and the
  eigenvalue nearest a deciding value must be separated by more than the drift. The dense eigensolver returns exact
  real values or exact conjugate pairs, so a real value leaves the real axis only by colliding with a neighbor; the
  growing-value ordering covers collisions above the floor, and below it collisions are checked, when the decision
  reads candidates, for loose-set real values below minus the count cut.
- Value drift. Each written value carries a bound on its move under the drift (DRIFT times the eigenvalue's modulus
  for a real or imaginary part, doubled first-order bounds for a growth time, Re sqrt(s^2) and a resolution ratio,
  and the move of every value that can become the top or the nearest for a largest real part or a distance), and
  figures() refuses a value closer than that bound to a rounding end.

The guards stop the script before it writes. Within the drift budget, a row that passes them compares alike at every
threshold in the band; the cluster of exact real values below the count cut in modulus, which a non-normal operator
can split by more than a linear drift, is covered by the measured identities and the count cut's margin alone.

Carried from the pinned validate as raw checks before any rounding: the GGS spread below 1e-4 across its four grids,
the collocation top within 1e-4 of the isotropic omega = 3 eigenvalue, the collocation distance to the stiffness 10
pair above 0.1, no oscillatory candidate on any search row that is not ill-posed (at every margin combination), and
none in the Bronnikov cases. Dropped from the pinned output: the rounding-level maxima of stable spectra, the counts
and lists of oscillatory candidates, the radial signal speed samples and the float residuals.

Controls. --self-test does the following:

- refuses a spectrum whose verdict a threshold moved by MARGIN changes;
- refuses a convergence distance between sampled levels, a coarse top of the second map scale at the floor, a
  converged growing leader tied behind a faster unconverged value, and a value within its drift of a rounding end;
- reproduces the pinned GGS control value from the recomputed spectrum;
- refuses a value on a rounding end, and writes one string on both sides of a power of ten;
- reproduces the pinned verdict of the stiffness 4 probe, and refuses a count cut that misses its candidate;
- refuses a moved control;
- shows that a relative move of 1e-10 on every eigenvalue leaves a row unchanged, and that a move of 1e-3 changes its
  s^2 string.

Prediction records in docs/evidence/cataldo-wormhole/, each committed before its held-out runs:
prediction-stability-verdicts.md for the first producer, prediction-stability-verdicts-revision.md for the margin grid,
prediction-stability-verdicts-headroom.md for the headroom guard and prediction-stability-verdicts-guards.md for the
completed guards.

Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from collections.abc import Iterator
from decimal import ROUND_HALF_EVEN, Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "gororoba_quantum", ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cataldo_wormhole_stability as cws  # noqa: E402
import numeric_platform as npf  # noqa: E402

from parallel import ordered_map  # noqa: E402

MARGIN = 1.1
EDGE = Decimal("1e-8")
MAX_FIGURES = 4
TOP_PAIRS = 4  # the pinned search matches the four fastest complex candidates of each scale
LEVELS = (1.0 / MARGIN, 1.0, MARGIN)
NOMINAL: dict[str, float] = {
    "conv0": 2e-3,
    "conv1": 2e-3,
    "pair": 2e-3,
    "agree": 2e-3,
    "match": 2e-3,
    "floor": cws.GROWTH_FLOOR,
    "imag": 1e-6,
    "ill": 2.5,
}
GROWING = "growing mode found, converged in resolution and map scale"
ILL = "ill-posed: growth rate unbounded with resolution (negative radial signal speed squared)"
POSITIVE = "unresolved: positive Re(s^2) with no eigenvalue converged across the two grids"
MATCHED = "unresolved: complex s^2 candidate matched across grids and map scales"
UNMATCHED = "unresolved: complex candidate without a converged match across map scales"
NONE = "none found in this bounded search"
DISAGREE = "unresolved: grids disagree"
SCALES = tuple(str(s) for s in cws.GRID_SCALES)
GGS_SPREAD = 1e-4
COLLOCATION_AGREEMENT = 1e-4
COLLOCATION_DISTANCE = 0.1
BACKGROUND = "residual zero at four sample points, 40-digit evaluation"

Spectra = dict[str, tuple[np.ndarray, np.ndarray]]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def rounded(v: Decimal, count: int) -> tuple[Decimal, Decimal, Decimal]:
    """v at count significant figures, half-even, and the two ends of the interval of values that round to it.

    The quantum follows the exponent of the rounded value, so a value that rounds up across a power of ten takes the
    quantum of the next decade. At a power of ten the interval is lopsided: the end toward zero lies half a quantum of
    the lower decade away.
    """
    require(v != 0 and v.is_finite() and count >= 1, f"no rounding interval for {v} at {count} figures")
    text = v.quantize(Decimal(1).scaleb(v.adjusted() - count + 1), rounding=ROUND_HALF_EVEN)
    quantum = Decimal(1).scaleb(text.adjusted() - count + 1)
    text = text.quantize(quantum, rounding=ROUND_HALF_EVEN)
    away = quantum / 2
    toward = quantum / 20 if abs(text) == Decimal(1).scaleb(text.adjusted()) else away
    if text > 0:
        return text, text - toward, text + away
    return text, text - away, text + toward


def figures(values: list[float], drifts: list[float] | None = None) -> str:
    """The shared string of values at the most significant figures up to MAX_FIGURES, under the EDGE guard.

    drifts bounds, per value, its move under a relative eigenvalue move of DRIFT; each value lies farther than both
    EDGE, relative, and its drift from both ends of its rounding interval at every figure count.
    """
    require(len(values) > 0 and all(np.isfinite(v) for v in values), f"non-finite or empty values: {values}")
    exact = [Decimal(float(v)) for v in values]
    require(all(v != 0 for v in exact), "a zero value has no significant figures")
    moves = [Decimal(0)] * len(exact) if drifts is None else [Decimal(float(d)) for d in drifts]
    require(len(moves) == len(exact) and all(m.is_finite() and m >= 0 for m in moves), f"bad drifts: {drifts}")
    shared: str | None = None
    for count in range(1, MAX_FIGURES + 1):
        strings = set()
        for v, move in zip(exact, moves, strict=True):
            text, low, high = rounded(v, count)
            end = min(v - low, high - v)
            require(end > abs(v) * EDGE, f"{float(v)!r} lies within {EDGE} of a rounding end at {count} figures")
            require(end > move, f"{float(v)!r} lies within its drift {float(move):.3g} of a rounding end at {count}")
            strings.add(format(text, "f"))
        if len(strings) == 1:
            shared = strings.pop()
    if shared is None:
        raise RuntimeError(f"the values share no leading figure: {values}")
    return shared


def converged(a: np.ndarray, b: np.ndarray, tol: float) -> list[complex]:
    return [complex(e) for e in a if np.min(np.abs(b - e)) / max(1.0, abs(e)) < tol]


def converged_sets(spectra: Spectra) -> dict[tuple[str, float], list[complex]]:
    """The converged eigenvalues of each scale at each level of the convergence match."""
    return {(k, f): converged(hi, lo, NOMINAL[CONV_KEY[k]] * f) for k, (lo, hi) in spectra.items() for f in LEVELS}


def classify(spectra: Spectra, conv: dict[str, list[complex]], p: dict[str, float]) -> tuple[str, complex | None]:
    """The decision of cws._search_row and its deciding eigenvalue, from the spectra and their converged sets."""
    grow = {k: sorted((v for v in c if v.real > p["floor"]), key=lambda v: -v.real) for k, c in conv.items()}
    lo0, hi0 = spectra[SCALES[0]]
    lo_top = float(np.max(lo0.real))
    ratio = float(np.max(hi0.real)) / lo_top if lo_top > p["floor"] else None
    ill = ratio is not None and ratio > p["ill"]
    top = max(float(np.max(x.real)) for pair in spectra.values() for x in pair)
    a, b = grow[SCALES[0]], grow[SCALES[1]]
    if ill:
        return ILL, None
    if a and b and abs(a[0].real - b[0].real) / a[0].real < p["agree"]:
        if max(abs(a[0].imag), abs(b[0].imag)) < p["agree"] * a[0].real:
            return GROWING, a[0]
    if not a and not b and top > p["floor"]:
        return POSITIVE, None
    if not a and not b:
        pairs = {
            k: sorted(
                (v for v in c if v.real <= p["floor"] and v.imag > 2.0 * p["pair"] * max(1.0, abs(v))),
                key=lambda v: -float(np.sqrt(v).real),
            )[:TOP_PAIRS]
            for k, c in conv.items()
        }
        match = next(
            (x for x in pairs[SCALES[0]] for y in pairs[SCALES[1]] if abs(x - y) / max(1.0, abs(x)) < p["match"]),
            None,
        )
        if match is not None:
            return MATCHED, match
        if candidates(conv, p):
            return UNMATCHED, None
        return NONE, None
    return DISAGREE, None


CONV_KEY = {SCALES[0]: "conv0", SCALES[1]: "conv1"}


def finite(spectra: Spectra, label: str) -> None:
    ok = all(np.all(np.isfinite(x)) for pair in spectra.values() for x in pair)
    require(ok, f"{label}: a spectrum holds a non-finite eigenvalue")


def classify_nominal(spectra: Spectra, p: dict[str, float] = NOMINAL) -> tuple[str, complex | None]:
    finite(spectra, "classify")
    sets = {k: converged(hi, lo, p[CONV_KEY[k]]) for k, (lo, hi) in spectra.items()}
    return classify(spectra, sets, p)


def candidates(conv: dict[str, list[complex]], p: dict[str, float]) -> bool:
    """Whether a converged eigenvalue below the growth floor leaves the real axis by more than the count cut."""
    return any(v.real <= p["floor"] and abs(v.imag) > p["imag"] for c in conv.values() for v in c)


def combinations() -> Iterator[dict[str, float]]:
    keys = tuple(NOMINAL)
    for factors in itertools.product(LEVELS, repeat=len(keys)):
        yield dict(zip(keys, factors, strict=True))


def margin_verdict(spectra: Spectra, label: str, no_candidates: bool = False) -> tuple[str, complex | None]:
    """The nominal decision, required at every margin combination, with the same deciding eigenvalue.

    no_candidates also requires, on a row that is not ill-posed, that no combination finds an oscillatory candidate.
    """
    finite(spectra, label)
    sets = converged_sets(spectra)

    Decision = tuple[tuple[str, complex | None], dict[str, list[complex]], dict[str, float]]

    def decide(factors: dict[str, float]) -> Decision:
        conv = {SCALES[0]: sets[(SCALES[0], factors["conv0"])], SCALES[1]: sets[(SCALES[1], factors["conv1"])]}
        p = {k: NOMINAL[k] * f for k, f in factors.items()}
        return classify(spectra, conv, p), conv, p

    nominal, _, _ = decide(dict.fromkeys(NOMINAL, 1.0))
    no_candidates = no_candidates and nominal[0] != ILL
    for factors in combinations():
        moved, conv, p = decide(factors)
        require(moved == nominal, f"{label}: the verdict moves from {nominal} to {moved} under {factors}")
        if no_candidates:
            require(not candidates(conv, p), f"{label}: an oscillatory candidate appears under {factors}")
    read = no_candidates or nominal[0] not in (GROWING, ILL, POSITIVE, DISAGREE)
    close = headroom(spectra, read)
    require(not close, f"{label}: within the margin or the drift of a decision: {close[:3]}")
    return nominal


def margin_grid_only(spectra: Spectra) -> str:
    """The verdict shared by every combination of the grid, without the headroom check."""
    sets = converged_sets(spectra)
    seen = set()
    for factors in combinations():
        conv = {k: sets[(k, factors[CONV_KEY[k]])] for k in SCALES}
        seen.add(classify(spectra, conv, {k: NOMINAL[k] * f for k, f in factors.items()})[0])
    require(len(seen) == 1, f"the grid moves the verdict: {seen}")
    return seen.pop()


# Declared bound on the relative move of an eigenvalue between numeric identities; measured at most 5.8e-11.
DRIFT = 1e-9


def band(q: float, t: float, drift: float) -> bool:
    """Whether q lies within the margin band of threshold t, widened by drift on each side."""
    return t / MARGIN - drift <= q <= t * MARGIN + drift


def pair_list(values: list[complex]) -> list[complex]:
    """Complex candidates at the loosest pair and floor settings, fastest first."""
    floor, cut = NOMINAL["floor"] * MARGIN, 2.0 * NOMINAL["pair"] / MARGIN
    keep = [v for v in values if v.real <= floor and v.imag > cut * max(1.0, abs(v)) - 2 * DRIFT]
    return sorted(keep, key=lambda v: -float(np.sqrt(v).real))


def loose_set(spectra: Spectra, k: str) -> list[complex]:
    """The fine-grid eigenvalues of scale k that converge at some threshold of the band under some identity.

    Every converged set that classify() reads, at any level and within the drift, is a subset of this one.
    """
    lo, hi = spectra[k]
    cut = NOMINAL[CONV_KEY[k]] * MARGIN + 2 * DRIFT
    return [complex(e) for e in hi if float(np.min(np.abs(lo - e))) / max(1.0, abs(e)) < cut]


def top_drift(x: np.ndarray) -> tuple[float, float]:
    """The largest real part of x and a bound on its move when every eigenvalue moves by DRIFT, relative.

    The largest real part is continuous in the eigenvalues: it moves by at most the largest move among the values
    that can reach the top, which is DRIFT times their modulus.
    """
    v = float(np.max(x.real))
    size = np.abs(x)
    lead = float(size[int(np.argmax(x.real))])
    near = size[x.real + DRIFT * size >= v - DRIFT * lead]
    return v, DRIFT * float(np.max(near))


def headroom(spectra: Spectra, candidates_read: bool) -> list[str]:
    """Every comparison that a threshold inside its margin band, or an eigenvalue move of DRIFT, could flip.

    The threshold grid samples three levels; this check covers the whole band: a quantity outside the widened band of
    its threshold compares alike for every threshold in the band and every identity within DRIFT. It also requires
    each ordering the decision reads (the growing values and the complex candidates of the loose set) to be separated
    by more than the drift, and the largest real part of each spectrum to clear the floor band. The dense eigensolver
    returns each eigenvalue of the real operator as an exact real number or one of an exact conjugate pair, so a real
    value leaves the real axis only by colliding with a neighbor.

    candidates_read says whether the decision reads the complex candidates: true when the growth tests fail at the
    nominal thresholds, or when the row must hold no oscillatory candidate. Otherwise the growth tests decide alone.
    """
    out: list[str] = []
    fl = NOMINAL["floor"]
    lo0, hi0 = spectra[SCALES[0]]
    vl, sl = top_drift(lo0)
    vh, sh = top_drift(hi0)
    if band(vl, fl, sl):
        out.append(f"top Re {vl:.6g} of the coarse grid at the growth floor")
    if vl > fl:
        ratio = vh / vl
        drift = ratio * (sh / max(abs(vh), fl) + sl / vl)
        if band(ratio, NOMINAL["ill"], drift):
            out.append(f"resolution ratio {ratio:.6g} at the ill-posed cut")
        elif ratio > NOMINAL["ill"]:
            return out  # ill-posed at every threshold in the band: the ill-posed test decides before any other
    # The positive-growth test reads the largest real part of all four spectra.
    for k, pair in spectra.items():
        for name, grid in zip(("coarse", "fine"), pair, strict=True):
            v, shift = top_drift(grid)
            if band(v, fl, shift):
                out.append(f"{k}: top Re {v:.6g} of the {name} grid at the growth floor")
    for k, (lo, hi) in spectra.items():
        conv_cut = NOMINAL[CONV_KEY[k]]
        loose_values = loose_set(spectra, k)
        if candidates_read:
            loose = conv_cut * MARGIN + 2 * DRIFT
            # The cluster of exact real values below the count cut in modulus is left to the measured identities.
            real = np.sort([e.real for e in hi if e.imag == 0 and NOMINAL["imag"] < abs(e.real) and e.real <= fl])
            near = [
                (x, y)
                for x, y in zip(real, real[1:], strict=False)
                if y - x <= 2 * DRIFT * max(abs(x), abs(y), 1.0)
                and min(np.min(np.abs(lo - x)) / max(1.0, abs(x)), np.min(np.abs(lo - y)) / max(1.0, abs(y))) <= loose
            ]
            if near:
                out.append(f"{k}: real eigenvalues within the drift of colliding, convergent: {near[:3]}")
        for e in hi:
            mag, size = max(1.0, abs(e)), abs(e)
            if e.imag == 0 and e.real <= fl / MARGIN - DRIFT * size:
                continue  # an exact real value below the floor: neither growth nor a candidate
            if e.imag != 0 and e.real <= fl / MARGIN - DRIFT * size and not candidates_read:
                continue  # a complex value below the floor, which only the candidate tests read
            d = float(np.min(np.abs(lo - e))) / mag
            if band(d, conv_cut, 2 * DRIFT):
                out.append(f"{k}: convergence distance {d:.6g} of {e}")
            if band(e.real, fl, DRIFT * size):
                out.append(f"{k}: Re {e.real:.6g} at the growth floor")
            if e.imag != 0 and e.real <= fl * MARGIN + DRIFT * size:
                if band(abs(e.imag), NOMINAL["imag"], DRIFT * size):
                    out.append(f"{k}: |Im| {abs(e.imag):.6g} at the count cut")
                if e.imag > 0 and band(e.imag / mag, 2.0 * NOMINAL["pair"], 2 * DRIFT):
                    out.append(f"{k}: Im/|s^2| {e.imag / mag:.6g} at the pair cut")
        # classify() orders the converged growing values; each converged set lies inside the loose set, so every
        # adjacent pair of the loose set's growing values must be separated, which also keeps each exact real
        # growing value from a collision.
        grow = sorted((e for e in loose_values if e.real > fl / MARGIN - DRIFT * abs(e)), key=lambda v: -v.real)
        for x, y in zip(grow, grow[1:], strict=False):
            if x.real - y.real <= 2 * DRIFT * max(abs(x), abs(y)):
                out.append(f"{k}: the growing values {x} and {y} are not separated")
        pairs = pair_list(loose_values) if candidates_read else []
        for x, y in zip(pairs, pairs[1:], strict=False):
            if float(np.sqrt(x).real - np.sqrt(y).real) <= 2 * DRIFT * max(1.0, abs(x), abs(y)):
                out.append(f"{k}: complex candidates {x} and {y} are not ordered beyond the drift")
    tops = {
        k: sorted((v for v in converged(hi, lo, NOMINAL[CONV_KEY[k]]) if v.real > fl), key=lambda v: -v.real)
        for k, (lo, hi) in spectra.items()
    }
    a, b = tops[SCALES[0]], tops[SCALES[1]]
    if a and b:
        r = abs(a[0].real - b[0].real) / a[0].real
        i = max(abs(a[0].imag), abs(b[0].imag)) / a[0].real
        drift = 4 * DRIFT * max(abs(a[0]), abs(b[0])) / a[0].real
        for name, q in (("real-part", r), ("imaginary-part", i)):
            if band(q, NOMINAL["agree"], drift):
                out.append(f"grid agreement {name} {q:.6g} at the agreement cut")
    if not candidates_read:
        return out
    first, second = pair_list(loose_set(spectra, SCALES[0])), pair_list(loose_set(spectra, SCALES[1]))
    for x in first:
        for y in second:
            q = abs(x - y) / max(1.0, abs(x))
            if band(q, NOMINAL["match"], 2 * DRIFT):
                out.append(f"pair match {q:.6g} of {x} and {y} at the match cut")
    return out


def nearest(spectrum: np.ndarray, target: complex) -> complex:
    """The eigenvalue of spectrum nearest target, refused unless it wins by more than the drift of both distances."""
    distance = np.abs(spectrum - target)
    order = np.argsort(distance, kind="stable")
    if len(order) > 1:
        gap = float(distance[order[1]] - distance[order[0]])
        require(gap > 4 * DRIFT * max(1.0, abs(target)), f"two eigenvalues tie for nearest to {target}: gap {gap:.3g}")
    return complex(spectrum[int(order[0])])


def row_digest(spectra: Spectra, label: str, no_candidates: bool = False) -> dict[str, Any]:
    """Verdict and deciding values of one row, each value from the four discretizations."""
    verdict, selected = margin_verdict(spectra, label, no_candidates)
    out: dict[str, Any] = {"verdict": verdict}
    if no_candidates and verdict != ILL:
        out["oscillatory_candidate"] = False
    every = [x for pair in spectra.values() for x in pair]
    if verdict == GROWING and selected is not None:
        values = [nearest(x, selected) for x in every]
        require(all(v.imag == 0.0 for v in values), f"{label}: a growing eigenvalue is off the real axis")
        out["s2"] = figures([v.real for v in values], [DRIFT * abs(v) for v in values])
        out["growth_time"] = figures([float(v.real) ** -0.5 for v in values], [time_drift(v.real) for v in values])
    elif verdict == MATCHED and selected is not None:
        values = [nearest(x, selected) for x in every]
        moves = [DRIFT * abs(v) for v in values]
        out["s2"] = [figures([v.real for v in values], moves), figures([v.imag for v in values], moves)]
        # |d sqrt(s^2)| = |d s^2| / (2 |sqrt(s^2)|) to first order; the bound doubles it.
        out["re_s"] = figures([complex(np.sqrt(v)).real for v in values], [DRIFT * abs(v) ** 0.5 for v in values])
    elif verdict == ILL:
        require(all(float(np.max(lo.real)) > NOMINAL["floor"] for lo, _ in spectra.values()), f"{label}: ratio base")
        ratios, moves = [], []
        for lo, hi in spectra.values():
            (top_hi, shift_hi), (top_lo, shift_lo) = top_drift(hi), top_drift(lo)
            ratios.append(top_hi / top_lo)
            moves.append(2 * (top_hi / top_lo) * (shift_hi / abs(top_hi) + shift_lo / top_lo))
        out["resolution_ratio"] = figures(ratios, moves)
    return {**out, "_selected": selected}


def time_drift(s2: float, shift: float | None = None) -> float:
    """A bound on the move of the growth time s2 ** -0.5 when s2 moves by shift (DRIFT * s2 by default).

    |d (s2 ** -0.5)| = shift / (2 s2 ** 1.5) to first order; the bound doubles it.
    """
    move = DRIFT * abs(s2) if shift is None else shift
    return move / abs(s2) ** 1.5


def ggs_spectrum(item: tuple[int, float]) -> np.ndarray:
    """The spectrum whose largest real part cws._control_item returns, from the same coefficients and helper."""
    n, scale = item
    fs = [lambda v: np.ones_like(v), lambda v: np.zeros_like(v), lambda v: 3.0 / (1.0 + v**2) ** 2]
    return cws._spectrum(fs, lambda v: np.ones_like(v), n, scale)


def agree(label: str, mine: str, pinned: str) -> None:
    require(mine == pinned, f"{label}: classify gives {mine!r}, the pinned search {pinned!r}")


def search_item(item: tuple[str, str, bool]) -> dict[str, Any]:
    omega, closure, search_row = item
    row, spectra = cws._search_row((omega, closure))
    label = f"{omega}:{closure}"
    digest = row_digest(spectra, label, no_candidates=search_row)
    agree(label, digest["verdict"], row["verdict"])
    return {"omega": omega, "closure": closure, **digest}


def bronnikov_spectrum(item: tuple[str, int, float, int, int, float]) -> np.ndarray:
    a_s, n, well, parity, grid, scale = item
    fs, weight = cws._bronnikov_eq9(float(Fraction(a_s)), n, well)
    return cws._spectrum(fs, weight, grid, scale, parity)


def pinned_bronnikov(spectra: dict[str, Spectra]) -> dict[str, Any]:
    """The reading of cws._bronnikov_item, by its own helpers, from the spectra this record reads."""
    out: dict[str, Any] = {}
    for _, name in PARITIES:
        lo, hi = spectra[name][SCALES[0]]
        conv = cws._converged(hi, lo)
        out[name] = cws._growing(conv)[:3]
        out[name + "_overstable_candidates"] = cws._overstable(conv)
        out[name + "_max_re_s2"] = max(float(np.max(x.real)) for pair in spectra[name].values() for x in pair)
    out["growing"] = bool(out["even"] or out["odd"])
    top = max(out["even_max_re_s2"], out["odd_max_re_s2"])
    out["unresolved"] = bool(not out["growing"] and top > cws.GROWTH_FLOOR)
    return out


def bronnikov_case(case: tuple[str, int, float], spectra: dict[str, Spectra]) -> dict[str, Any]:
    """One Bronnikov (2013) case from its spectra: per parity, the growing value and the absence of candidates."""
    for name, per in spectra.items():
        finite(per, f"Bronnikov {case} {name}")
        close = headroom(per, True)
        require(not close, f"Bronnikov {case} {name}: within the margin or the drift of a decision: {close[:3]}")
    pinned = pinned_bronnikov(spectra)
    out: dict[str, Any] = {"a": case[0], "n": case[1], "mutant_well": str(case[2])}
    require(not pinned["unresolved"], f"Bronnikov {case}: the pinned case is unresolved")
    for name in ("even", "odd"):
        lo, hi = spectra[name][SCALES[0]]
        sets = {f: converged(hi, lo, NOMINAL["conv0"] * f) for f in LEVELS}
        found: set[tuple[bool, complex | None]] = set()
        for f_conv, f_floor, f_imag in itertools.product(LEVELS, repeat=3):
            floor, conv = NOMINAL["floor"] * f_floor, sets[f_conv]
            grow = sorted((v for v in conv if v.real > floor), key=lambda v: -v.real)
            found.add((bool(grow), grow[0] if grow else None))
            cand = any(v.real <= floor and abs(v.imag) > NOMINAL["imag"] * f_imag for v in conv)
            require(not cand, f"Bronnikov {case} {name}: an oscillatory candidate at {(f_conv, f_floor, f_imag)}")
        require(len(found) == 1, f"Bronnikov {case} {name}: the growing set moves within the margin: {found}")
        seen, leading = found.pop()
        require(seen == bool(pinned[name]), f"Bronnikov {case} {name}: differs from the pinned case")
        require(pinned[name + "_overstable_candidates"] == 0, f"Bronnikov {case} {name}: pinned count {pinned}")
        if seen and leading is not None:
            require(leading == pinned[name][0], f"Bronnikov {case} {name}: leading value differs")
            values = [nearest(x, leading) for pair in spectra[name].values() for x in pair]
            require(all(v.imag == 0.0 for v in values), f"Bronnikov {case} {name}: growing value off the real axis")
            out[name + "_s2"] = figures([v.real for v in values], [DRIFT * abs(v) for v in values])
        top = max(float(np.max(x.real)) for pair in spectra[name].values() for x in pair)
        require(seen or top < NOMINAL["floor"] / (10 * MARGIN), f"Bronnikov {case} {name}: Re(s^2) near the floor")
    out["growing"] = pinned["growing"]
    return out


def dispatch(item: tuple[str, Any]) -> Any:
    kind, arg = item
    if kind == "search":
        return search_item(arg)
    if kind == "bronnikov-spectrum":
        return bronnikov_spectrum(arg)
    if kind == "ggs":
        return ggs_spectrum(arg)
    if kind == "ggs-exact":
        cws.ggs_control_exact()  # raises unless V, the static solution and W hold symbolically
        return True
    if kind == "background":
        worst = cws.background_check(Fraction(arg))["max_rel_residual"]
        require(worst == 0.0, f"background residual at omega = {arg}: {worst}")
        return {"omega": arg, "kappa_rho_and_p_r": BACKGROUND}
    return cws.chebyshev_cross_check(arg)["spectrum"]


BRONNIKOV = tuple((a, n, 0.0) for a, n in cws.BRONNIKOV_CASES) + (("1/2", 2, cws.BRONNIKOV_MUTANT_WELL),)
PARITIES = ((1, "even"), (-1, "odd"))


def items() -> list[tuple[str, Any]]:
    search = [(o, c, True) for o in cws.OMEGAS for c in cws.CLOSURES] + [
        ("1", f"bronnikov:{a}:{n}", True) for a, n in cws.BRONNIKOV_CASES
    ]
    return (
        [("search", s) for s in search]
        + [("search", (o, c, False)) for o, c in cws.CLOSURE_PROBES]
        + [
            ("bronnikov-spectrum", (*case, parity, grid, scale))
            for case in BRONNIKOV
            for parity, _ in PARITIES
            for scale in cws.GRID_SCALES
            for grid in cws.GRID_N
        ]
        + [("ggs", (n, s)) for s in cws.GRID_SCALES for n in cws.GRID_N]
        + [("ggs-exact", None)]
        + [("collocation", ("3", closure, 301, 4.0)) for closure in ("isotropic", "stiff:10")]
        + [("background", o) for o in cws.OMEGAS]
    )


def build_result() -> dict[str, Any]:
    plan = items()
    found = ordered_map(dispatch, plan, min_items=1)
    by_kind: dict[str, list[Any]] = {}
    for (kind, _), value in zip(plan, found, strict=True):
        by_kind.setdefault(kind, []).append(value)
    rows = by_kind["search"]
    n_search = len(cws.OMEGAS) * len(cws.CLOSURES) + len(cws.BRONNIKOV_CASES)
    selected = {f"{r['omega']}:{r['closure']}": r.pop("_selected") for r in rows}
    ggs = [top_drift(x) for x in by_kind["ggs"]]
    tops = [v for v, _ in ggs]
    require(max(tops) - min(tops) < GGS_SPREAD, f"GGS control not converged across its grids: {tops}")
    scalar = selected["1:slope"]
    require(scalar is not None, "the omega = 1 slope row has no deciding eigenvalue")
    times = [1.0 / float(np.sqrt(t)) for t in tops]
    gap = max(abs(1.0 / float(np.sqrt(scalar.real)) - t) for t in times)
    require(gap < 1e-3, f"ghost-scalar equivalence: the omega = 1 slope time differs from the GGS times by {gap}")
    iso_spectrum, stiff_spectrum = by_kind["collocation"]
    iso_top, iso_shift = top_drift(iso_spectrum)
    iso_fd = selected["3:isotropic"]
    require(iso_fd is not None and abs(iso_top - iso_fd.real) < COLLOCATION_AGREEMENT, f"collocation: {iso_top}")
    pair = selected["3:stiff:10"]
    require(pair is not None, "the stiffness 10 pair has no deciding eigenvalue")
    gaps = np.abs(stiff_spectrum - pair)
    distance = float(np.min(gaps))
    require(distance > COLLOCATION_DISTANCE, f"collocation now carries the stiffness 10 candidate: {distance}")
    # The smallest distance is continuous: it moves by at most the move of the pair plus that of a value that can
    # become nearest.
    reach = np.abs(stiff_spectrum)[gaps <= distance + 2 * DRIFT * (np.abs(stiff_spectrum) + abs(pair))]
    distance_drift = DRIFT * (float(np.max(reach)) + abs(pair))
    spectra = iter(by_kind["bronnikov-spectrum"])
    cases = []
    for case in BRONNIKOV:
        per: dict[str, Spectra] = {}
        for _, name in PARITIES:
            per[name] = {}
            for scale in SCALES:
                lo, hi = next(spectra), next(spectra)
                per[name][scale] = (lo, hi)
        cases.append(bronnikov_case(case, per))
    return {
        "script": "scripts/cataldo_stability_verdicts.py",
        "source": "scripts/cataldo_wormhole_stability.py",
        "rule": {
            "verdict_margin": str(MARGIN),
            "margin_combinations": len(LEVELS) ** len(NOMINAL),
            "edge": str(EDGE),
            "max_figures": MAX_FIGURES,
            "top_pairs": TOP_PAIRS,
            "drift": repr(DRIFT),
            "thresholds": {k: repr(v) for k, v in NOMINAL.items()},
        },
        "background": by_kind["background"],
        "control_ellis_bronnikov": {
            "growth_time": figures([v**-0.5 for v in tops], [time_drift(v, s) for v, s in ggs]),
            "published": str(cws.GGS_TABLE_I_TAU_OVER_R_GAMMA0),
            "master_equation_exact": by_kind["ggs-exact"][0],
            "spread_below": str(GGS_SPREAD),
        },
        "control_bronnikov_2013": cases,
        "search": rows[:n_search],
        "closure_probe": rows[n_search:],
        "collocation": {
            "grid": "Chebyshev collocation, n = 301, y = 4 x / sqrt(1 - x^2)",
            "isotropic_top_s2": figures([iso_top], [iso_shift]),
            "isotropic_agreement_below": str(COLLOCATION_AGREEMENT),
            "stiff10_nearest_distance": figures([distance], [distance_drift]),
        },
    }


def validate(result: dict[str, Any]) -> None:
    """The claims of the pinned validate that this record carries, on its strings."""
    ggs = result["control_ellis_bronnikov"]
    require(ggs["published"] == str(cws.GGS_TABLE_I_TAU_OVER_R_GAMMA0), f"GGS published value moved: {ggs}")
    require(ggs["master_equation_exact"] is True, f"GGS master equation unchecked: {ggs}")
    require(abs(Fraction(ggs["growth_time"]) - Fraction(ggs["published"])) < Fraction(1, 1000), f"GGS control: {ggs}")
    require([b["omega"] for b in result["background"]] == list(cws.OMEGAS), "background checks missing")
    rows = {(r["omega"], r["closure"]): r for r in result["search"]}
    probe = {r["closure"]: r for r in result["closure_probe"]}
    require(list(probe) == [c for _, c in cws.CLOSURE_PROBES], f"closure probes missing: {list(probe)}")
    scalar = rows[("1", "slope")]
    require(scalar["verdict"] == GROWING, f"omega = 1 slope lost its mode: {scalar}")
    require(
        abs(Fraction(scalar["growth_time"]) - Fraction(ggs["growth_time"])) < Fraction(1, 1000),
        f"ghost-scalar equivalence: {scalar}, {ggs}",
    )
    iso1 = rows[("1", "isotropic")]
    require(iso1["verdict"] == GROWING, "omega = 1 isotropic lost its mode")
    require(abs(Fraction(iso1["s2"]) - Fraction(scalar["s2"])) > Fraction(1, 10), "isotropic closure equals scalar")
    for key in (("3", "slope"), ("3", "isotropic")):
        require(rows[key]["verdict"] == GROWING, f"omega = 3 lost its growing mode: {rows[key]}")
    for key in (("-3/2", "slope"), ("-3/2", "isotropic")):
        require(rows[key]["verdict"] == ILL, f"phantom branch expected ill-posed: {rows[key]}")
    for key, row in rows.items():
        require(row["verdict"] == ILL or row.get("oscillatory_candidate") is False, f"candidate on {key}: {row}")
    for a_s, n_s in cws.BRONNIKOV_CASES:
        require(rows[("1", f"bronnikov:{a_s}:{n_s}")]["verdict"] == NONE, f"comoving Bronnikov reading: {a_s}, {n_s}")
    bron = result["control_bronnikov_2013"]
    keys = [(c["a"], c["n"], c["mutant_well"]) for c in bron]
    require(keys == [(a, n, str(w)) for a, n, w in BRONNIKOV], f"Bronnikov cases missing: {keys}")
    require(all(not c["growing"] for c in bron[:-1]), f"Bronnikov stable verdict lost: {bron}")
    require(bron[-1]["growing"], f"Bronnikov mutant found no mode: {bron}")
    require(probe["stiff:4"]["verdict"] == UNMATCHED, f"stiffness 4 candidate unreported: {probe['stiff:4']}")
    stiff10 = probe["stiff:10"]
    require(stiff10["verdict"] == MATCHED, f"stiffness 10 pair lost: {stiff10}")
    require(abs(Fraction(stiff10["re_s"]) - Fraction("0.0685")) < Fraction(1, 1000), f"stiffness 10 moved: {stiff10}")
    require(probe["stiff:3.3"]["verdict"] == NONE, f"mode kept above the stiffness threshold: {probe['stiff:3.3']}")
    require(probe["stiff:3.2"]["verdict"] == GROWING, "mode lost below the stiffness threshold")
    require(0 < Fraction(probe["stiff:3.2"]["s2"]) < Fraction(1, 20), f"stiffness 3.2 mode: {probe['stiff:3.2']}")
    b100, b1000 = Fraction(probe["beta:100"]["s2"]), Fraction(probe["beta:1000"]["s2"])
    require(Fraction(9, 16) < b1000 < b100, f"tangential response bracket: {b100}, {b1000}")
    require(probe["beta:-100"]["verdict"].startswith("unresolved"), "unconverged growth read as a verdict")
    colloc = result["collocation"]
    require(colloc["isotropic_agreement_below"] == str(COLLOCATION_AGREEMENT), f"collocation bound moved: {colloc}")
    require(ggs["spread_below"] == str(GGS_SPREAD), f"GGS spread bound moved: {ggs}")
    iso3 = Fraction(rows[("3", "isotropic")]["s2"])
    require(abs(Fraction(colloc["isotropic_top_s2"]) - iso3) < Fraction(1, 1000), f"collocation: {colloc}")
    status = {b["kappa_rho_and_p_r"] for b in result["background"]}
    require(status == {BACKGROUND}, f"background status moved: {status}")
    distance = Fraction(result["collocation"]["stiff10_nearest_distance"])
    require(distance > Fraction(1, 10), f"collocation now carries the stiffness 10 candidate: {distance}")


def synthetic(values: list[complex]) -> Spectra:
    base = np.array(values, dtype=complex)
    return {s: (base.copy(), base.copy()) for s in SCALES}


def rejection(reason: str, action: Any) -> None:
    try:
        action()
    except RuntimeError as exc:
        require(reason in str(exc), f"refused for another reason: {exc}")
        return
    raise RuntimeError(f"accepted a mutant that should fail with {reason!r}")


def run_self_test() -> None:
    # A growth floor crossing inside the margin moves the verdict, so the row is refused.
    rejection("the verdict moves", lambda: row_digest(synthetic([1.05e-6, -1.0, -2.0]), "near floor"))
    # Convergence distances between the sampled levels of their threshold: every combination returns one verdict,
    # and a cut between the levels would return another, so the headroom check refuses the row.
    fine = np.array([w for y in (0.05, 0.06, 0.07, 0.08, 0.09) for w in (-0.5 + y * 1j, -0.5 - y * 1j)])
    coarse = fine + np.where(np.abs(fine.imag) == 0.05, 0.00190, 0.00195)
    second = np.array([-0.5 + 0.05j, -0.5 - 0.05j])
    between = {SCALES[0]: (coarse, fine), SCALES[1]: (second, second)}
    require(margin_grid_only(between) == UNMATCHED, "the between-levels row is not unmatched on the grid")
    rejection("within the margin", lambda: row_digest(between, "between levels"))
    # A coarse-grid top of the second map scale just inside the floor band: the grid agrees, the band check refuses.
    t = NOMINAL["floor"] / MARGIN * (1 - 5e-10)
    low = np.array([t, -1.0, -2.0])
    rest = np.array([-1.0, -2.0, -3.0])
    edge = {SCALES[0]: (rest, rest), SCALES[1]: (low, rest)}
    require(margin_grid_only(edge) == NONE, "the coarse-top row is not none on the grid")
    rejection("of the coarse grid at the growth floor", lambda: row_digest(edge, "coarse top"))
    # A converged leader shielded by a faster unconverged value: the loose-set ordering check refuses the tie.
    near = [2.0, 2.0 - 1e-10 + 1j, 2.0 - 1e-10 - 1j, -1.0]
    shield = {s: (np.array(near), np.array([4.0, *near])) for s in SCALES}
    require(margin_grid_only(shield) == GROWING, "the shielded row is not growing on the grid")
    rejection("are not separated", lambda: row_digest(shield, "shielded"))
    # A written value closer to a rounding end than its drift is refused.
    rejection("within its drift", lambda: figures([0.17771], [5e-5]))
    # The GGS spectrum reproduces the value of the pinned control item.
    smallest = (min(cws.GRID_N), cws.GRID_SCALES[0])
    require(float(np.max(ggs_spectrum(smallest).real)) == cws._control_item(smallest), "GGS spectrum differs")
    # A value on a rounding end is refused; a power of ten gives one string from either side.
    rejection("of a rounding end", lambda: figures([0.125, 0.125]))
    rejection("share no leading figure", lambda: figures([0.21, 0.79]))
    require(figures([1 - 1e-10]) == figures([1 + 1e-10]) == "1.000", "a power of ten splits the string")
    require(figures([-10 + 1e-9]) == figures([-10 - 1e-9]) == "-10.00", "a negative power of ten splits the string")
    # A growing row near the omega = 3 slope values; an identity-sized move keeps it, a larger one moves s^2.
    real = {
        SCALES[0]: (np.array([2.21970534, -1.0, -3.0]), np.array([2.21969073, -1.0, -3.0])),
        SCALES[1]: (np.array([2.21975196, -1.0, -3.0]), np.array([2.21970249, -1.0, -3.0])),
    }
    nominal = row_digest(real, "real")
    require(nominal["verdict"] == GROWING and nominal["s2"] == "2.220", f"the slope-like row: {nominal}")
    tiny = {k: (lo * (1 + 1e-10), hi * (1 - 1e-10)) for k, (lo, hi) in real.items()}
    require(row_digest(tiny, "tiny")["s2"] == nominal["s2"], "a relative move of 1e-10 changed s^2")
    big = row_digest({k: (lo * (1 + 1e-3), hi * (1 + 1e-3)) for k, (lo, hi) in real.items()}, "big")
    require(big["verdict"] == GROWING and big["s2"] != nominal["s2"], f"a relative move of 1e-3 kept s^2: {big}")
    # The transcription reproduces the pinned verdict of the stiffness 4 probe, whose one candidate has
    # |Im(s^2)| = 7.7e-4; a count cut of 1e-3 misses it, and the comparison with the pinned verdict refuses that.
    row, spectra = cws._search_row(("3", "stiff:4"))
    agree("3:stiff:4", classify_nominal(spectra)[0], row["verdict"])
    wide = {**NOMINAL, "imag": 1e-3}
    require(classify_nominal(spectra, wide)[0] == NONE, "a count cut of 1e-3 still sees the stiffness 4 candidate")
    rejection("classify gives", lambda: agree("3:stiff:4", classify_nominal(spectra, wide)[0], row["verdict"]))
    # Moved controls are refused.
    good = build_result()
    validate(good)
    for reason, path, value in (
        ("GGS published value moved", ("control_ellis_bronnikov", "published"), "0.900"),
        ("Bronnikov cases missing", ("control_bronnikov_2013",), []),
        ("stiffness 3.2 mode", ("closure_probe", 2, "s2"), "-0.0204"),
        ("tangential response bracket", ("closure_probe", 4, "s2"), "0.5800"),
        ("stiffness 4 candidate unreported", ("closure_probe", 0, "verdict"), NONE),
    ):
        moved = json.loads(json.dumps(good))
        target: Any = moved
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
        rejection(reason, lambda moved=moved: validate(moved))


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path, help="write the validated JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and require byte equality with PATH")
    group.add_argument("--self-test", action="store_true", help="run the guards and controls")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        print("cataldo_stability_verdicts self-test: PASS")
        return 0
    result = build_result()
    validate(result)
    data = (json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    if args.out is not None:
        args.out.write_bytes(data)
        npf.sidecar(args.out).write_text(npf.serialized(), encoding="utf-8")
        return 0
    if args.check.read_bytes() != data:
        require(False, f"byte mismatch against {args.check}: {npf.mismatch_detail(args.check)}")
    print(f"cataldo_stability_verdicts check: PASS ({args.check})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
