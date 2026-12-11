"""Growth times of the omega = 3 Casimir-like wormhole under two declared closures, as decimal strings.

Claim. docs/evidence/cataldo-wormhole/growth-times.json holds the e-folding time of the growing even radial mode of
the omega = 3 throat under the slope and the isotropic tangential closure, in units of r0/c at four decimals. The
values replay two rows of the bounded mode search of scripts/cataldo_wormhole_stability.py at that script's grids and
map scales. The declared response model and the reach of the search are stated there; this record adds no stability
statement to them.

Arithmetic. The search is IEEE double: dense eigenvalues of a second-order finite-difference operator. Each closure
gives four values of Re s^2, the top eigenvalue of the coarse and of the fine grid at each map scale. A string T is
written once every one of the four lies strictly between (T + h)^-2 and (T - h)^-2, with h half a unit of the last
decimal. That comparison runs on exact rationals, so no square root and no rounding mode decides it. The record holds
strings and integers and no float, and a numeric identity that carries a value across a rounding end stops the script
before it writes.

Inputs. Retained: the eight isotropic roots of docs/evidence/cataldo-stability-shooting/shooting.json, found by
shooting, whose 1/Re(s) must round to the isotropic string.

Controls. --self-test refuses the isotropic values offered under the slope label, refuses to write at seven decimals,
where the four discretizations disagree, and refuses a value that sits on a rounding end.
Prediction record: docs/evidence/cataldo-wormhole/prediction-growth-times.md, committed before this script existed.

Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Callable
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
RULE = "written once Re s^2 of the coarse and the fine grid at each map scale all give a growth time that rounds to it"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def rounding_ends(estimate: float, decimals: int) -> tuple[str, Fraction, Fraction]:
    """The decimal nearest an estimate and the two ends of the values that round to it."""
    step = Fraction(1, 10**decimals)
    nearest = round(Fraction(estimate) / step)
    half = Fraction(1, 2)
    return format(nearest * step, f".{decimals}f"), (nearest - half) * step, (nearest + half) * step


def growth_string(s2: float, decimals: int = DECIMALS) -> str:
    """1/sqrt(s2) as a decimal string; s2 must lie strictly inside the reciprocal squares of the rounding ends."""
    require(math.isfinite(s2) and s2 > 0, f"no growing eigenvalue: {s2!r}")
    text, low, high = rounding_ends(1 / math.sqrt(s2), decimals)
    require(low > 0 and 1 / high**2 < Fraction(s2) < 1 / low**2, f"growth time on a rounding end: {s2!r}")
    return text


def period_string(re_s: float, decimals: int = DECIMALS) -> str:
    """1/re_s as a decimal string by the rule of growth_string."""
    require(math.isfinite(re_s) and re_s > 0, f"no growing root: {re_s!r}")
    text, low, high = rounding_ends(1 / re_s, decimals)
    require(low > 0 and 1 / high < Fraction(re_s) < 1 / low, f"growth time on a rounding end: {re_s!r}")
    return text


def growth_values(closure: str) -> dict[str, Any]:
    """One search row at the throat omega: its verdict and Re s^2 on the coarse and the fine grid at each map scale."""
    row = cws._search_item((THROAT_OMEGA, closure))
    values: list[float] = []
    for scale in cws.GRID_SCALES:
        grid = row["grids"][str(scale)]
        converged = grid["converged_growing_s2"]
        require(
            bool(converged) and converged[0][0] == grid["max_re_s2_n_hi"],
            f"the top fine-grid eigenvalue of the {closure} closure at map scale {scale} is not the converged mode",
        )
        values += [grid["max_re_s2_n_lo"], grid["max_re_s2_n_hi"]]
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
    roots = [root["re_s"] for root in retained if root["closure"] == "isotropic"]
    require(len(roots) == SHOOTING_ROOTS, f"{len(roots)} isotropic shooting roots")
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
    # Mutant 1: each closure's values under the other's label; the slope row then reads the isotropic time.
    exchanged = [{**values, "closure": item["closure"]} for item, values in zip(found, reversed(found), strict=True)]
    rejection("the slope growth time left its predicted string", lambda: validate(build_rows(exchanged)))
    # Mutant 2: seven decimals, finer than the discretization error; the four values no longer share a string.
    rejection("the discretizations of the slope closure disagree", lambda: build_rows(found, decimals=7))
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
