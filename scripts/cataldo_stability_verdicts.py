"""Identity-stable record of the bounded mode search of scripts/cataldo_wormhole_stability.py, shooting aside.

Claim. docs/evidence/cataldo-wormhole/stability-verdicts.json holds the following:

- the verdict that the pinned search computes for each search row and closure probe, with the eigenvalues that decide
  it, as decimal strings;
- the two controls: the Gonzalez-Guzman-Sarbach growth time, and the Bronnikov-Lipatova-Novikov-Shatskiy cases with
  their mutant;
- the collocation cross-check and the exact background checks.

The declared response model and the claim bound are those of the pinned script, which keeps its bytes; this record
adds no stability statement to them. The shooting replay of the pinned script, and its retained record
docs/evidence/cataldo-stability-shooting/shooting.json, lie outside this record.

Arithmetic. The spectra are IEEE double: the dense eigenvalues of the pinned finite-difference operator at the coarse
and the fine grid of each map scale. Between numeric identities (BLAS kernel, CPU dispatch) the same eigenvalue moves
by about 1e-10 relative; between the four discretizations it moves by about 1e-5. Two rules keep the bytes on the
second scale:

- Verdict margin. classify() transcribes the decision of the pinned _search_row from the four spectra. At the
  nominal thresholds it must return the pinned verdict. It is run again with each threshold alone multiplied and
  divided by MARGIN: the convergence match, the complex-pair cut, the grid agreement, the pair match, the growth floor,
  the count cut and the ill-posed ratio. The row is written only when every run returns the nominal verdict.
- Value strings. A value is written at the most significant figures, up to MAX_FIGURES, at which every one of its
  discretizations rounds alike (half-even, from the exact binary value). It is written only when each lies farther
  than EDGE, relative, from every rounding end at every figure count from 1 to MAX_FIGURES.

The guards stop the script before it writes, so a numeric identity that would move a verdict or a string ends the
run rather than writing other bytes.

Dropped from the pinned output: the rounding-level maxima of stable spectra, the counts and lists of oscillatory
candidates, the radial signal speed samples and the float residuals. The background residual is required to be exactly
zero.

Controls. --self-test does the following:

- refuses a spectrum whose verdict a threshold moved by MARGIN changes;
- refuses a value on a rounding end;
- refuses a transcription of the decision that departs from the pinned verdict;
- refuses a moved control;
- shows that a relative move of 1e-10 on every eigenvalue leaves every row unchanged, and that a move of 1e-3
  changes a string.

Prediction record: docs/evidence/cataldo-wormhole/prediction-stability-verdicts.md, committed before the held-out run.

Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import json
import sys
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

from parallel import ordered_map  # noqa: E402

MARGIN = 1.1
EDGE = 1e-8
MAX_FIGURES = 4
NOMINAL: dict[str, float] = {
    "conv": 2e-3,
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


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def figures(values: list[float]) -> str:
    """The shared string of values at the most significant figures up to MAX_FIGURES, under the EDGE guard."""
    require(len(values) > 0 and all(np.isfinite(v) for v in values), f"non-finite or empty values: {values}")
    exact = [Decimal(float(v)) for v in values]
    shared: str | None = None
    for count in range(1, MAX_FIGURES + 1):
        strings = set()
        for v in exact:
            require(v != 0, "a zero value has no significant figures")
            quantum = Decimal(1).scaleb(v.adjusted() - count + 1)
            text = v.quantize(quantum, rounding=ROUND_HALF_EVEN)
            # The nearest rounding end sits half a quantum from the rounded value.
            end = min(abs(v - (text + quantum / 2)), abs(v - (text - quantum / 2)))
            require(end > abs(v) * Decimal(EDGE), f"{float(v)!r} lies within {EDGE} of a rounding end at {count}")
            strings.add(str(text))
        if len(strings) == 1:
            shared = strings.pop()
    if shared is None:
        raise RuntimeError(f"the values share no leading figure: {values}")
    return shared


def converged(a: np.ndarray, b: np.ndarray, tol: float) -> list[complex]:
    return [complex(e) for e in a if np.min(np.abs(b - e)) / max(1.0, abs(e)) < tol]


def classify(spectra: dict[str, tuple[np.ndarray, np.ndarray]], p: dict[str, float]) -> tuple[str, dict[str, Any]]:
    """The decision of cws._search_row from the coarse and fine spectrum of each map scale, at thresholds p."""
    conv = {k: converged(hi, lo, p["conv"]) for k, (lo, hi) in spectra.items()}
    grow = {k: sorted((v for v in c if v.real > p["floor"]), key=lambda v: -v.real) for k, c in conv.items()}
    lo0, hi0 = spectra[SCALES[0]]
    lo_top = float(np.max(lo0.real))
    ratio = float(np.max(hi0.real)) / lo_top if lo_top > p["floor"] else None
    top = max(float(np.max(x.real)) for pair in spectra.values() for x in pair)
    a, b = grow[SCALES[0]], grow[SCALES[1]]
    if ratio is not None and ratio > p["ill"]:
        return ILL, {}
    if a and b and abs(a[0].real - b[0].real) / a[0].real < p["agree"]:
        if max(abs(a[0].imag), abs(b[0].imag)) < p["agree"] * a[0].real:
            return GROWING, {"s2": a[0]}
    if not a and not b and top > p["floor"]:
        return POSITIVE, {}
    if not a and not b:
        pairs = {
            k: sorted(
                (v for v in c if v.real <= p["floor"] and v.imag > 2.0 * p["pair"] * max(1.0, abs(v))),
                key=lambda v: -float(np.sqrt(v).real),
            )
            for k, c in conv.items()
        }
        match = next(
            (x for x in pairs[SCALES[0]] for y in pairs[SCALES[1]] if abs(x - y) / max(1.0, abs(x)) < p["match"]),
            None,
        )
        if match is not None:
            return MATCHED, {"pair": match}
        if any(v.real <= p["floor"] and abs(v.imag) > p["imag"] for c in conv.values() for v in c):
            return UNMATCHED, {}
        return NONE, {}
    return DISAGREE, {}


def perturbed() -> list[dict[str, float]]:
    return [{**NOMINAL, key: NOMINAL[key] * f} for key in NOMINAL for f in (MARGIN, 1.0 / MARGIN)]


def margin_verdict(spectra: dict[str, tuple[np.ndarray, np.ndarray]], label: str) -> tuple[str, dict[str, Any]]:
    verdict, found = classify(spectra, NOMINAL)
    for p in perturbed():
        moved = classify(spectra, p)[0]
        require(moved == verdict, f"{label}: the verdict moves from {verdict!r} to {moved!r} under {p}")
    return verdict, found


def nearest(spectrum: np.ndarray, target: complex) -> complex:
    return complex(spectrum[int(np.argmin(np.abs(spectrum - target)))])


def row_digest(spectra: dict[str, tuple[np.ndarray, np.ndarray]], label: str) -> dict[str, Any]:
    """Verdict and deciding values of one row, each value from the four discretizations."""
    verdict, found = margin_verdict(spectra, label)
    out: dict[str, Any] = {"verdict": verdict}
    every = [x for pair in spectra.values() for x in pair]
    if verdict == GROWING:
        values = [nearest(x, found["s2"]) for x in every]
        require(all(abs(v.imag) == 0.0 for v in values), f"{label}: a growing eigenvalue is off the real axis")
        out["s2"] = figures([v.real for v in values])
        out["growth_time"] = figures([1.0 / float(np.sqrt(v.real)) for v in values])
    elif verdict == MATCHED:
        values = [nearest(x, found["pair"]) for x in every]
        out["s2"] = [figures([v.real for v in values]), figures([v.imag for v in values])]
        out["re_s"] = figures([complex(np.sqrt(v)).real for v in values])
    elif verdict == ILL:
        out["resolution_ratio"] = figures(
            [float(np.max(hi.real)) / float(np.max(lo.real)) for lo, hi in spectra.values()]
        )
    return out


def agree(label: str, mine: str, pinned: str) -> None:
    require(mine == pinned, f"{label}: classify gives {mine!r}, the pinned search {pinned!r}")


def search_item(item: tuple[str, str]) -> dict[str, Any]:
    row, spectra = cws._search_row(item)
    label = ":".join(item)
    digest = row_digest(spectra, label)
    agree(label, digest["verdict"], row["verdict"])
    return {"omega": item[0], "closure": item[1], **digest}


def bronnikov_item(item: tuple[str, int, float]) -> dict[str, Any]:
    """One Bronnikov (2013) case: per parity, the growing values and the absence of candidates, under the margin."""
    a_s, n, well = item
    fs, weight = cws._bronnikov_eq9(float(Fraction(a_s)), n, well)
    pinned = cws._bronnikov_item(item)
    out: dict[str, Any] = {"a": a_s, "n": n, "mutant_well": str(well)}
    growing = False
    for parity, name in ((1, "even"), (-1, "odd")):
        spectra = {
            str(scale): tuple(cws._spectrum(fs, weight, g, scale, parity) for g in cws.GRID_N)
            for scale in cws.GRID_SCALES
        }
        lo, hi = spectra[SCALES[0]]
        for p in [NOMINAL, *perturbed()]:
            conv = converged(hi, lo, p["conv"])
            seen = bool([v for v in conv if v.real > p["floor"]])
            cand = any(v.real <= p["floor"] and abs(v.imag) > p["imag"] for v in conv)
            require(seen == bool(pinned[name]) and not cand, f"Bronnikov {item} {name}: moves under {p}")
        if pinned[name]:
            growing = True
            values = [nearest(x, complex(*pinned[name][0])) for pair in spectra.values() for x in pair]
            out[name + "_s2"] = figures([v.real for v in values])
        top = max(float(np.max(x.real)) for pair in spectra.values() for x in pair)
        require(
            pinned[name] or top < NOMINAL["floor"] / (10 * MARGIN), f"Bronnikov {item} {name}: Re(s^2) near the floor"
        )
    require(growing == pinned["growing"] and not pinned["unresolved"], f"Bronnikov {item}: flags moved: {pinned}")
    out["growing"] = growing
    return out


def background_item(omega: str) -> dict[str, Any]:
    worst = cws.background_check(Fraction(omega))["max_rel_residual"]
    require(worst == 0.0, f"background residual at omega = {omega}: {worst}")
    return {"omega": omega, "kappa_rho_and_p_r": "exact at four sample points"}


def dispatch(item: tuple[str, Any]) -> Any:
    kind, arg = item
    if kind == "search":
        return search_item(arg)
    if kind == "bronnikov":
        return bronnikov_item(arg)
    if kind == "ggs":
        return cws._control_item(arg)
    if kind == "background":
        return background_item(arg)
    return cws.chebyshev_cross_check(arg)["spectrum"]


def items() -> list[tuple[str, Any]]:
    search = [(o, c) for o in cws.OMEGAS for c in cws.CLOSURES] + [
        ("1", f"bronnikov:{a}:{n}") for a, n in cws.BRONNIKOV_CASES
    ]
    bron = [(a, n, 0.0) for a, n in cws.BRONNIKOV_CASES] + [("1/2", 2, cws.BRONNIKOV_MUTANT_WELL)]
    return (
        [("search", s) for s in search]
        + [("search", s) for s in cws.CLOSURE_PROBES]
        + [("bronnikov", b) for b in bron]
        + [("ggs", (n, s)) for s in cws.GRID_SCALES for n in cws.GRID_N]
        + [("collocation", ("3", closure, 301, 4.0)) for closure in ("isotropic", "stiff:10")]
        + [("background", o) for o in cws.OMEGAS]
    )


def build_result() -> dict[str, Any]:
    found = ordered_map(dispatch, items(), min_items=1)
    kinds = [kind for kind, _ in items()]
    n_search = len(cws.OMEGAS) * len(cws.CLOSURES) + len(cws.BRONNIKOV_CASES)
    rows = [f for f, k in zip(found, kinds, strict=True) if k == "search"]
    tops = [f for f, k in zip(found, kinds, strict=True) if k == "ggs"]
    iso, stiff = (f for f, k in zip(found, kinds, strict=True) if k == "collocation")
    stiff10 = next(r for r in rows[n_search:] if r["closure"] == "stiff:10")
    target = complex(float(stiff10["s2"][0]), float(stiff10["s2"][1]))
    return {
        "script": "scripts/cataldo_stability_verdicts.py",
        "source": "scripts/cataldo_wormhole_stability.py",
        "rule": {
            "verdict_margin": str(MARGIN),
            "edge": str(EDGE),
            "max_figures": MAX_FIGURES,
            "thresholds": {k: repr(v) for k, v in NOMINAL.items()},
        },
        "background": [f for f, k in zip(found, kinds, strict=True) if k == "background"],
        "control_ellis_bronnikov": {
            "growth_time": figures([1.0 / float(np.sqrt(v)) for v in tops]),
            "published": "0.846",
        },
        "control_bronnikov_2013": [f for f, k in zip(found, kinds, strict=True) if k == "bronnikov"],
        "search": rows[:n_search],
        "closure_probe": rows[n_search:],
        "collocation": {
            "grid": "Chebyshev collocation, n = 301, y = 4 x / sqrt(1 - x^2)",
            "isotropic_top_s2": figures([float(np.max(iso.real))]),
            "stiff10_nearest_distance": figures([float(np.min(np.abs(stiff - target)))]),
        },
    }


def validate(result: dict[str, Any]) -> None:
    """The claims of the pinned validate that this record carries, on its strings."""
    ggs = result["control_ellis_bronnikov"]
    require(abs(Fraction(ggs["growth_time"]) - Fraction(ggs["published"])) < Fraction(1, 1000), f"GGS control: {ggs}")
    rows = {(r["omega"], r["closure"]): r for r in result["search"]}
    probe = {r["closure"]: r for r in result["closure_probe"]}
    scalar = rows[("1", "slope")]
    require(scalar["verdict"] == GROWING, f"omega = 1 slope lost its mode: {scalar}")
    require(
        abs(Fraction(scalar["growth_time"]) - Fraction(ggs["growth_time"])) < Fraction(1, 1000),
        f"ghost-scalar equivalence: {scalar}, {ggs}",
    )
    require(rows[("1", "isotropic")]["verdict"] == GROWING, "omega = 1 isotropic lost its mode")
    require(
        abs(Fraction(rows[("1", "isotropic")]["s2"]) - Fraction(scalar["s2"])) > Fraction(1, 10), "isotropic = scalar"
    )
    for key in (("3", "slope"), ("3", "isotropic")):
        require(rows[key]["verdict"] == GROWING, f"omega = 3 lost its growing mode: {rows[key]}")
    for key in (("-3/2", "slope"), ("-3/2", "isotropic")):
        require(rows[key]["verdict"] == ILL, f"phantom branch expected ill-posed: {rows[key]}")
    for a_s, n_s in cws.BRONNIKOV_CASES:
        require(rows[("1", f"bronnikov:{a_s}:{n_s}")]["verdict"] == NONE, f"comoving Bronnikov reading: {a_s}, {n_s}")
    bron = result["control_bronnikov_2013"]
    require(all(not c["growing"] for c in bron if c["mutant_well"] == "0.0"), f"Bronnikov stable verdict lost: {bron}")
    require(all(c["growing"] for c in bron if c["mutant_well"] != "0.0"), f"Bronnikov mutant found no mode: {bron}")
    require(probe["stiff:4"]["verdict"] == UNMATCHED, f"stiffness 4 candidate unreported: {probe['stiff:4']}")
    stiff10 = probe["stiff:10"]
    require(stiff10["verdict"] == MATCHED, f"stiffness 10 pair lost: {stiff10}")
    require(abs(Fraction(stiff10["re_s"]) - Fraction("0.0685")) < Fraction(1, 1000), f"stiffness 10 moved: {stiff10}")
    require(probe["stiff:3.3"]["verdict"] == NONE, f"mode kept above the stiffness threshold: {probe['stiff:3.3']}")
    require(probe["stiff:3.2"]["verdict"] == GROWING, "mode lost below the stiffness threshold")
    require(Fraction(probe["stiff:3.2"]["s2"]) < Fraction(1, 20), f"stiffness 3.2 mode too fast: {probe['stiff:3.2']}")
    b100, b1000 = Fraction(probe["beta:100"]["s2"]), Fraction(probe["beta:1000"]["s2"])
    require(Fraction(9, 16) < b1000 < b100, f"tangential response bracket: {b100}, {b1000}")
    require(probe["beta:-100"]["verdict"].startswith("unresolved"), "unconverged growth read as a verdict")
    iso = rows[("3", "isotropic")]
    require(
        abs(Fraction(result["collocation"]["isotropic_top_s2"]) - Fraction(iso["s2"])) < Fraction(1, 1000),
        f"collocation against the isotropic row: {result['collocation']}, {iso}",
    )
    distance = Fraction(result["collocation"]["stiff10_nearest_distance"])
    require(distance > Fraction(1, 10), f"collocation now carries the stiffness 10 candidate: {distance}")


def synthetic(values: list[complex]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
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
    # A value on a rounding end at some figure count is refused.
    rejection("of a rounding end", lambda: figures([0.125, 0.125]))
    rejection("share no leading figure", lambda: figures([0.21, 0.79]))
    # A clean growing row: four equal spectra.
    clean = row_digest(synthetic([2.2197, -1.0, -3.0]), "clean")
    require(clean == {"verdict": GROWING, "s2": "2.220", "growth_time": "0.6712"}, f"a clean growing row: {clean}")
    # An identity-sized move leaves the digest unchanged; a discretization-sized move changes a string.
    real = {
        "2.0": (np.array([2.21970534, -1.0, -3.0]), np.array([2.21969073, -1.0, -3.0])),
        "4.0": (np.array([2.21975196, -1.0, -3.0]), np.array([2.21970249, -1.0, -3.0])),
    }
    nominal = row_digest(real, "real")
    tiny = {k: (lo * (1 + 1e-10), hi * (1 + 1e-10)) for k, (lo, hi) in real.items()}
    require(row_digest(tiny, "tiny") == nominal, "a relative move of 1e-10 changed the digest")
    big = {k: (lo * (1 + 1e-3), hi * (1 + 1e-3)) for k, (lo, hi) in real.items()}
    require(row_digest(big, "big") != nominal, "a relative move of 1e-3 left the digest unchanged")
    # The transcription reproduces the pinned verdict; with the growth floor removed it departs from it.
    _, spectra = cws._search_row(("3", "stiff:3.3"))
    require(classify(spectra, NOMINAL)[0] == NONE, "classify departs from the pinned stiffness 3.3 verdict")
    rejection("classify gives", lambda: agree("3:stiff:3.3", classify(spectra, {**NOMINAL, "floor": -1.0})[0], NONE))
    # Moved controls are refused.
    good = build_result()
    validate(good)
    moved = json.loads(json.dumps(good))
    moved["control_ellis_bronnikov"]["growth_time"] = "0.9000"
    rejection("GGS control", lambda: validate(moved))
    moved = json.loads(json.dumps(good))
    next(r for r in moved["closure_probe"] if r["closure"] == "stiff:4")["verdict"] = NONE
    rejection("stiffness 4 candidate unreported", lambda: validate(moved))
    moved = json.loads(json.dumps(good))
    next(r for r in moved["closure_probe"] if r["closure"] == "beta:1000")["s2"] = "0.5800"
    rejection("tangential response bracket", lambda: validate(moved))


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
        return 0
    require(args.check.read_bytes() == data, f"byte mismatch against {args.check}")
    print(f"cataldo_stability_verdicts check: PASS ({args.check})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
