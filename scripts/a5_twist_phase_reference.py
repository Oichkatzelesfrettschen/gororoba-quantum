"""Phase-referenced readout of the A_5 twist: the scalar part of a product recovers the signed matrix Q.

Claim. docs/evidence/a5-twist-phase-reference/predictions.md states R1 to R5, written before the first run. For a pure
unit e_k take x = e_a and y = e_a + e_b with b = a xor k; the twisted product x <>_Q y equals -e_0 + sigma Q e_k with
sigma = cd_sign(32, a, b). The projection probabilities p_0 onto e_0 and p_+- onto (e_0 +- e_l)/sqrt 2 of the
normalized product give Q[l, k] = -(p_+ - p_-) / (2 sigma p_0), so one product reads a column of Q, including the sign
that the Gram form h_Q, which depends on Q^2 alone, loses at the indefinite involution qind.

Arithmetic. Python Fraction throughout; products come from a5_twist_moments.twisted_product over cd_core. No random draw
enters. Columns and unit Gram values map through parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_twist_phase_reference.py --out PATH
    "$PYTHON" -B -W error scripts/a5_twist_phase_reference.py --check PATH
    "$PYTHON" -B -W error scripts/a5_twist_phase_reference.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import a5_twist_moments as tm  # noqa: E402

import cd_core  # noqa: E402
import parallel  # noqa: E402

DIMENSION = tm.DIMENSION
PURE = tm.PURE
TWISTS = ("scalar:1", "scalar:-1", "q1", "q3", "qind")
REFLECTED_UNIT = 10
"""qind is -1 on e_10 and the identity on the other pure units (a5_twist_moments.twist_matrix)."""
Matrix = list[list[Fraction]]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"a5_twist_phase_reference: {message}")


def probe_pair(k: int) -> tuple[int, int, int]:
    """The least a in 1..31 whose partner b = a xor k is a pure unit other than a, with sigma = cd_sign(32, a, b)."""
    a = next(i for i in range(1, DIMENSION) if (i ^ k) not in (0, i))
    b = a ^ k
    return a, b, cd_core.cd_sign(DIMENSION, a, b)


def column_product(q: Matrix, k: int) -> tuple[list[Fraction], int]:
    a, b, sigma = probe_pair(k)
    x = tm.unit(a)
    y = [p + r for p, r in zip(tm.unit(a), tm.unit(b), strict=True)]
    return tm.twisted_product(q, x, y), sigma


def probabilities(w: list[Fraction], row: int) -> tuple[Fraction, Fraction, Fraction]:
    """p_0 onto e_0 and p_+- onto (e_0 +- e_row)/sqrt 2 of w / |w|."""
    norm = sum((c * c for c in w), Fraction(0))
    return w[0] * w[0] / norm, (w[0] + w[row]) ** 2 / (2 * norm), (w[0] - w[row]) ** 2 / (2 * norm)


def read_column(w: list[Fraction], sigma: int) -> list[Fraction]:
    column = []
    for row in range(1, DIMENSION):
        p0, plus, minus = probabilities(w, row)
        column.append(-(plus - minus) / (2 * sigma * p0))
    return column


def column_reading(job: tuple[Matrix, int]) -> list[Fraction]:
    q, k = job
    w, sigma = column_product(q, k)
    require(w[0] == -1, f"scalar reference of column {k} is {w[0]}, not -1")
    return read_column(w, sigma)


def read_matrix(q: Matrix) -> Matrix:
    """The readout of every column: entry [l - 1][k - 1] is the reading of Q[l, k]."""
    columns = parallel.ordered_map(column_reading, [(q, k) for k in range(1, DIMENSION)], min_items=2)
    return [[columns[c][r] for c in range(PURE)] for r in range(PURE)]


def mismatches(read: Matrix, expected: Matrix) -> list[tuple[int, int]]:
    return [(r + 1, c + 1) for r in range(PURE) for c in range(PURE) if read[r][c] != expected[r][c]]


def gram_value(job: tuple[Matrix, int]) -> Fraction:
    """h_Q(e_u) = Tr((L^Q_(e_u))^T L^Q_(e_u)) on all 32 coordinates, the form of the twist-moment record."""
    q, u = job
    total = Fraction(0)
    for m in range(DIMENSION):
        total += sum((c * c for c in tm.twisted_product(q, tm.unit(u), tm.unit(m))), Fraction(0))
    return total


def gram_values(q: Matrix) -> list[Fraction]:
    return parallel.ordered_map(gram_value, [(q, u) for u in range(1, DIMENSION)], min_items=2)


def intensities(w: list[Fraction]) -> list[Fraction]:
    norm = sum((c * c for c in w), Fraction(0))
    return [c * c / norm for c in w]


def build_result() -> dict[str, Any]:
    twists = {name: tm.twist_matrix(name) for name in TWISTS}
    recovery = {}
    for name, q in twists.items():
        bad = mismatches(read_matrix(q), q)
        recovery[name] = {"entries": PURE * PURE, "mismatches": len(bad)}
    identity, qind = twists["scalar:1"], twists["qind"]
    k = REFLECTED_UNIT
    w_i, sigma = column_product(identity, k)
    w_r, _ = column_product(qind, k)
    _, plus_i, minus_i = probabilities(w_i, k)
    _, plus_r, minus_r = probabilities(w_r, k)
    a, b, _ = probe_pair(k)
    gram_equal = gram_values(identity) == gram_values(qind)
    untwisted_against_qind = mismatches(read_matrix(identity), qind)
    return {
        "R1_recovery": recovery,
        "R2_gram_blind_pair": {
            "probe": {"k": k, "a": a, "b": b, "sigma": sigma},
            "gram_form_equal_on_31_units": gram_equal,
            "coordinate_intensities_equal": intensities(w_i) == intensities(w_r),
            "contrast_identity": str(plus_i - minus_i),
            "contrast_qind": str(plus_r - minus_r),
        },
        "R3_intensity_only_readout_separates": intensities(w_i) != intensities(w_r),
        "R4_untwisted_product_against_qind": [list(p) for p in untwisted_against_qind],
        "R5_minus_identity_read_as": "-I in the cd_core basis"
        if read_matrix(twists["scalar:-1"]) == twists["scalar:-1"]
        else "other",
    }


def validate(result: dict[str, Any]) -> None:
    for name in TWISTS:
        require(result["R1_recovery"][name] == {"entries": 961, "mismatches": 0}, f"R1: {name}")
    r2 = result["R2_gram_blind_pair"]
    require(r2["gram_form_equal_on_31_units"], "R2: Gram form differs between I and qind")
    require(r2["coordinate_intensities_equal"], "R2: coordinate intensities differ at k = 10")
    require(Fraction(r2["contrast_identity"]) == -Fraction(r2["contrast_qind"]) != 0, "R2: contrasts are not opposite")
    require(not result["R3_intensity_only_readout_separates"], "R3: the intensity-only readout separates I and qind")
    require(result["R4_untwisted_product_against_qind"] == [[10, 10]], "R4: the untwisted product")
    require(result["R5_minus_identity_read_as"] == "-I in the cd_core basis", "R5: -I")


def self_test() -> None:
    q = tm.twist_matrix("q3")
    w, sigma = column_product(q, 2)
    require(read_column(w, sigma)[2] == Fraction(1, 5), "self-test: the off-diagonal entry Q[3, 2] of q3")
    flipped = [-c if i == 3 else c for i, c in enumerate(w)]
    require(read_column(flipped, sigma)[2] == Fraction(-1, 5), "self-test: a flipped coordinate flips the reading")
    require(read_column(w, -sigma)[2] == Fraction(-1, 5), "self-test: a wrong table sign flips the reading")
    wrong = [[Fraction(int(r == c)) for c in range(PURE)] for r in range(PURE)]
    require(len(mismatches(read_matrix(wrong), tm.twist_matrix("q1"))) == 2, "self-test: I read against q1")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    result = build_result()
    validate(result)
    text = serialize(result)
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
        return
    require(args.check.read_text(encoding="utf-8") == text, f"{args.check} differs from the recomputed record")


if __name__ == "__main__":
    main()
