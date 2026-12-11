"""Growth times of the omega = 3 Casimir-like wormhole under two declared closures, as decimal strings.

Claim. docs/evidence/cataldo-wormhole/growth-times.json holds the e-folding time of the growing even radial mode of
the omega = 3 throat under the slope and the isotropic tangential closure, in units of r0/c at four decimals. The
values replay two rows of the bounded mode search of scripts/cataldo_wormhole_stability.py at that script's grids and
map scales. The declared response model and the reach of the search are stated there; this record adds no stability
statement to them.

Arithmetic. The search is IEEE double: dense eigenvalues of a second-order finite-difference operator. Each closure
gives four values of s^2, one per spectrum the search row reads: the coarse and the fine grid at each map scale. A
spectrum must hold exactly one eigenvalue above the growth floor of the search, and that eigenvalue must be real, so
1/sqrt(s^2) is its e-folding time and the four values are one mode. A string T is written once every one of the four
lies strictly between (T + h)^-2 and (T - h)^-2, with h half a unit of the last decimal. That comparison runs on exact
rationals, so no square root and no rounding mode decides it. The record holds strings and integers and no float, and
a numeric identity that carries a value across a rounding end stops the script before it writes.

Inputs. Retained: the eight isotropic roots of docs/evidence/cataldo-stability-shooting/shooting.json, one per outer
condition, outer radius and start of the shooting run, whose 1/Re(s) must round to the isotropic string. That file
names no omega; its producer shoots at omega = 3.

Controls. --self-test refuses each closure's values under the other's label and the slope values under the isotropic
label alone, refuses to write either closure at seven decimals, where the four discretizations disagree, refuses a
spectrum with a second growing eigenvalue or a growing eigenvalue off the real axis, and refuses a value that sits on
a rounding end.
Prediction record: docs/evidence/cataldo-wormhole/prediction-growth-times.md, committed before this script existed.

Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Callable, Iterable
from fractions import Fraction
from functools import partial
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "gororoba_quantum", ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cataldo_wormhole_stability as cws  # noqa: E402

from parallel import ordered_map  # noqa: E402

SHOOTING = "docs/evidence/cataldo-stability-shooting/shooting.json"
THROAT_OMEGA = "3"
DECIMALS = 4
PREDICTED = {"slope": "0.6712", "isotropic": "1.0731"}
SHOOTING_ROOTS = 8
VERDICT = "growing mode found, converged in resolution and map scale"
RULE = (
    "written once the growing eigenvalue s^2 of the coarse and of the fine grid at each map scale, the one eigenvalue "
    "above the growth floor there and real, all give a growth time that rounds to it"
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def rounding_ends(estimate: float, decimals: int) -> tuple[str, Fraction, Fraction]:
    """The decimal nearest an estimate and the two ends of the values that round to it."""
    step = Fraction(1, 10**decimals)
    nearest = round(Fraction(estimate) / step)
    half = Fraction(1, 2)
    return format(nearest * step, f".{decimals}f"), (nearest - half) * step, (nearest + half) * step


def inside(value: Fraction, low: Fraction, high: Fraction, power: int) -> bool:
    """value**(-1/power) lies strictly between low and high; a low end below zero bounds nothing."""
    return 1 / high**power < value and (low < 0 or value < 1 / low**power)


def growth_string(s2: float, decimals: int = DECIMALS) -> str:
    """1/sqrt(s2) as a decimal string; s2 must lie strictly inside the reciprocal squares of the rounding ends."""
    require(math.isfinite(s2) and s2 > 0, f"no growing eigenvalue: {s2!r}")
    text, low, high = rounding_ends(1 / math.sqrt(s2), decimals)
    require(inside(Fraction(s2), low, high, 2), f"growth time on a rounding end: {s2!r}")
    return text


def period_string(re_s: float, decimals: int = DECIMALS) -> str:
    """1/re_s as a decimal string by the rule of growth_string."""
    require(math.isfinite(re_s) and re_s > 0, f"no growing root: {re_s!r}")
    text, low, high = rounding_ends(1 / re_s, decimals)
    require(inside(Fraction(re_s), low, high, 1), f"growth time on a rounding end: {re_s!r}")
    return text


def growing_eigenvalue(spectrum: Iterable[complex], where: str) -> float:
    """The one eigenvalue s^2 of a spectrum above the growth floor of the search; it must be real."""
    above = [complex(value) for value in spectrum if value.real > cws.GROWTH_FLOOR]
    require(len(above) == 1, f"{len(above)} growing eigenvalues on {where}")
    require(above[0].imag == 0.0, f"the growing eigenvalue on {where} is not real: {above[0]!r}")
    return above[0].real


def growth_values(closure: str) -> dict[str, Any]:
    """One search row at the throat omega: its verdict and the growing eigenvalue of each spectrum it read."""
    row, spectra = cws._search_row((THROAT_OMEGA, closure))
    values = [
        growing_eigenvalue(spectrum, f"the grid of {points} points at map scale {scale} of the {closure} closure")
        for scale in cws.GRID_SCALES
        for points, spectrum in zip(cws.GRID_N, spectra[str(scale)], strict=True)
    ]
    return {"closure": closure, "verdict": row["verdict"], "s2": values}


def growth_row(decimals: int, found: dict[str, Any]) -> dict[str, str]:
    """The record row of one closure; its discretizations must share one string."""
    strings = sorted({growth_string(value, decimals) for value in found["s2"]})
    closure = found["closure"]
    require(
        len(strings) == 1, f"the discretizations of the {closure} closure disagree at {decimals} decimals: {strings}"
    )
    return {"closure": closure, "growth_time_r0_over_c": strings[0], "verdict": found["verdict"]}


def search() -> list[dict[str, Any]]:
    return ordered_map(growth_values, list(PREDICTED))


def build_rows(found: list[dict[str, Any]], decimals: int = DECIMALS) -> list[dict[str, str]]:
    return ordered_map(partial(growth_row, decimals), found)


def validate(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    """Every statement the README makes about the record."""
    require([row["closure"] for row in rows] == list(PREDICTED), "the closures of the record moved")
    for row in rows:
        closure, text = row["closure"], row["growth_time_r0_over_c"]
        require(row["verdict"] == VERDICT, f"the search verdict of the {closure} closure reads: {row['verdict']}")
        require(text == PREDICTED[closure], f"the {closure} growth time left its predicted string: {text}")
    retained = json.loads((ROOT / SHOOTING).read_text(encoding="utf-8"))["roots"]
    isotropic = [root for root in retained if root["closure"] == "isotropic"]
    settings = {(root["bc"], root["l_out"], root["y0"]) for root in isotropic}
    require(
        len(isotropic) == len(settings) == SHOOTING_ROOTS,
        f"{len(isotropic)} isotropic shooting roots under {len(settings)} settings",
    )
    roots = [root["re_s"] for root in isotropic]
    for root, text in zip(roots, ordered_map(period_string, roots), strict=True):
        require(text == PREDICTED["isotropic"], f"the shooting root {root!r} gives {text}")
    return rows


def build_result() -> dict[str, Any]:
    return {
        "closures": validate(build_rows(search())),
        "decimals": DECIMALS,
        "grid_points": list(cws.GRID_N),
        "map_scales": [str(Fraction(scale)) for scale in cws.GRID_SCALES],
        "omega": THROAT_OMEGA,
        "rule": RULE,
        "shooting_roots": SHOOTING_ROOTS,
        "unit": "r0/c",
    }


def rejection(message: str, attempt: Callable[[], Any]) -> None:
    """Require attempt to stop on the requirement whose message begins with message."""
    try:
        attempt()
    except RuntimeError as error:
        require(str(error).startswith(message), f"rejected for another reason: {error}")
        return
    raise RuntimeError(f"accepted where it must stop: {message}")


def run_self_test() -> None:
    found = search()
    validate(build_rows(found))
    slope, isotropic = found
    # Mutant 1: each closure's values under the other's label, then the slope values under the isotropic label alone.
    exchanged = [{**isotropic, "closure": "slope"}, {**slope, "closure": "isotropic"}]
    rejection("the slope growth time left its predicted string", lambda: validate(build_rows(exchanged)))
    doubled = [slope, {**slope, "closure": "isotropic"}]
    rejection("the isotropic growth time left its predicted string", lambda: validate(build_rows(doubled)))
    # Mutant 2: seven decimals, finer than the discretization error; the four values of each closure then disagree.
    rejection("the discretizations of the slope closure disagree", partial(growth_row, 7, slope))
    rejection("the discretizations of the isotropic closure disagree", partial(growth_row, 7, isotropic))
    # Mutant 3: a second eigenvalue above the floor, a spectrum with none, and a growing eigenvalue off the real
    # axis, where 1/sqrt(Re s^2) is no longer the e-folding time.
    top = slope["s2"][0]
    require(growing_eigenvalue([top, -1.0, cws.GROWTH_FLOOR], "a control") == top, "the control spectrum moved")
    rejection("2 growing eigenvalues", lambda: growing_eigenvalue([top, 0.5 * top, -1.0], "a control"))
    rejection("0 growing eigenvalues", lambda: growing_eigenvalue([-1.0, cws.GROWTH_FLOOR], "a control"))
    rejection(
        "the growing eigenvalue on a control is not real", lambda: growing_eigenvalue([top * (1 + 1e-3j)], "a control")
    )
    # The rounding rule: 1/sqrt(4) = 0.5 is written at one decimal, and 1/sqrt(16) = 0.25 sits on an end there.
    require(growth_string(4.0, 1) == "0.5" and period_string(0.5, 0) == "2", "an exact value moved")
    rejection("growth time on a rounding end", lambda: growth_string(16.0, 1))
    rejection("growth time on a rounding end", lambda: period_string(4.0, 1))
    rejection("no growing eigenvalue", lambda: growth_string(-1.0))


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write the JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and require byte equality with PATH")
    group.add_argument("--self-test", action="store_true", help="run the controls")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        print("cataldo_growth_times self-test: PASS")
        return 0
    data = (json.dumps(build_result(), indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    if args.out is not None:
        args.out.write_bytes(data)
        return 0
    if args.check is not None:
        require(args.check.read_bytes() == data, f"byte mismatch against {args.check}")
        print(f"cataldo_growth_times check: PASS ({args.check})")
        return 0
    sys.stdout.write(data.decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
