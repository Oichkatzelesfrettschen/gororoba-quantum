"""Four-term A_5 blocks lifted to A_6: signs, kernels and the fold at 64D (MATH-332).

Claim. docs/evidence/a5-four-term-64d-lift/predictions.md states L1 to L9, each written before its run. For the two
two-flat operands of gororoba_quantum/pathion_four_term_block.py (B12, C8) and for every pure two-flat operand of A_5
(1085), the record builds L_(p, q) at 64D for the lifts (O, 0), (0, O), (O, O) and (O, -O) from cd_core's exact
product, cuts it into coset blocks, compares each 4 x 4 block with the table predicted from the 32D signs, and reports
the exact nullity of every block and the shape of the folded operator F L F^(-1), with F(u, v) = (u + v, u - v).

Arithmetic. Every matrix is an integer matrix; ranks, kernels, characteristic polynomials and determinants are exact
(python-flint). The 64D operator comes from cd_core.left_mult_matrix_exact(64, .); the predicted tables come from
cd_core.cd_sign(32, ., .) alone, so the comparison has two sources. No random draw enters. Census items map through
parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_four_term_64d_lift.py --out PATH
    "$PYTHON" -B -W error scripts/a5_four_term_64d_lift.py --check PATH
    "$PYTHON" -B -W error scripts/a5_four_term_64d_lift.py --self-test
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from collections import Counter
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

import flint

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402
import parallel  # noqa: E402
import pathion_four_term_block as pft  # noqa: E402

HALF = 32
DIM = 64
Sign = Callable[[int, int], int]
Matrix = list[list[int]]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"a5_four_term_64d_lift: {message}")


def sign32(a: int, x: int) -> int:
    return cd_core.cd_sign(HALF, a, x)


def integer_matrix(exact: Any) -> Matrix:
    out: Matrix = []
    for row in exact:
        values = [Fraction(v) for v in row]
        require(all(v.denominator == 1 for v in values), "a non-integer operator entry")
        out.append([int(v) for v in values])
    return out


def operator(terms: tuple[int, ...], lift: str, scale: int = 1) -> Matrix:
    """L_(p, q) at 64D for the lift O0 = (O, 0), 0O = (0, O), OpO = (O, O) or OmO = (O, -O)."""
    low = 1 if lift in ("O0", "OpO", "OmO") else 0
    high = {"0O": 1, "OpO": 1, "OmO": -1}.get(lift, 0)
    vector = [Fraction(0)] * DIM
    for index, a in enumerate(terms):
        coefficient = scale if index == 0 else 1
        vector[a] += low * coefficient
        vector[HALF + a] += high * coefficient
    return integer_matrix(cd_core.left_mult_matrix_exact(DIM, vector))


def operator32(terms: tuple[int, ...]) -> Matrix:
    vector = [Fraction(0)] * HALF
    for a in terms:
        vector[a] += 1
    return integer_matrix(cd_core.left_mult_matrix_exact(HALF, vector))


def span(vectors: tuple[int, ...]) -> list[int]:
    """The F_2 span of the generators, listed by n = sum n_i 2^i."""
    out = []
    for n in range(1 << len(vectors)):
        x = 0
        for i, v in enumerate(vectors):
            if n >> i & 1:
                x ^= v
        out.append(x)
    return out


def cosets(subspace: list[int], size: int) -> list[int]:
    """The least representative of each coset of the subspace in F_2^k, size = 2^k."""
    seen: set[int] = set()
    reps = []
    for c in range(size):
        if c not in seen:
            reps.append(c)
            seen.update(c ^ v for v in subspace)
    return reps


def block(matrix: Matrix, rows: list[int], cols: list[int]) -> Matrix:
    """The submatrix on rows x cols; every other entry of these columns must be zero."""
    row_set = set(rows)
    for j in cols:
        require(all(matrix[i][j] == 0 for i in range(len(matrix)) if i not in row_set), "a column leaves its coset")
    return [[matrix[i][j] for j in cols] for i in rows]


def nullity(m: Matrix) -> int:
    return len(m[0]) - int(flint.fmpz_mat(m).rank())


def kernel(m: Matrix) -> list[list[int]]:
    """An integer basis of the rational kernel (the first nullity columns of fmpz_mat.nullspace)."""
    basis, dim = flint.fmpz_mat(m).nullspace()
    return [[int(basis[i, j]) for i in range(basis.nrows())] for j in range(int(dim))]


def gram(m: Matrix) -> Matrix:
    n = len(m[0])
    return [[sum(m[r][i] * m[r][j] for r in range(len(m))) for j in range(n)] for i in range(n)]


def charpoly(m: Matrix) -> list[int]:
    return [int(c) for c in flint.fmpz_mat(gram(m)).charpoly().coeffs()]


def predicted_four(terms: tuple[int, ...], lift: str, c: int, high_input: bool, sign: Sign) -> Matrix:
    """The 4 x 4 block that L1 or L2 predicts on the input coset (32 if high_input) + c + V0, from 32D signs only."""
    a0 = terms[0]
    u1, u2 = a0 ^ terms[1], a0 ^ terms[2]
    m = [[0] * 4 for _ in range(4)]
    for k in range(4):
        a = a0 ^ ((k & 1) * u1) ^ ((k >> 1 & 1) * u2)
        for n in range(4):
            x = c ^ ((n & 1) * u1) ^ ((n >> 1 & 1) * u2)
            if lift == "O0":
                value = sign(x, a) if high_input else sign(a, x)
            elif high_input:
                value = sign(x, a) if x != 0 else -1
            else:
                value = -sign(a, x) if x != 0 else sign(a, x)
            m[n ^ k][n] = value
    return m


def signed_equivalence(m: Matrix, partner: Matrix) -> list[int] | None:
    """Column signs d with m = D_r partner D for some row signs D_r, or None."""
    for d in itertools.product((1, -1), repeat=len(m)):
        ok = True
        for i in range(len(m)):
            scaled = [partner[i][j] * d[j] for j in range(len(m))]
            if m[i] != scaled and m[i] != [-v for v in scaled]:
                ok = False
                break
        if ok:
            return list(d)
    return None


def four_term_blocks(terms: tuple[int, ...], lift: str, sign: Sign = sign32) -> dict[str, Any]:
    """L1 to L3 for one operand and the lift (O, 0) or (0, O)."""
    full = operator(terms, lift)
    full32 = operator32(terms)
    a0 = terms[0]
    v0 = span((a0 ^ terms[1], a0 ^ terms[2]))
    shift = 0 if lift == "O0" else HALF
    entries_ok = table_ok = spectrum_ok = kernel_ok = signed_ok = True
    null64 = null32 = 0
    nullities = []
    for c in cosets(v0, HALF):
        partner = block(full32, [c ^ a0 ^ v for v in v0], [c ^ v for v in v0])
        null32 += nullity(partner)
        for high_input in (False, True):
            base = c | (HALF if high_input else 0)
            m = block(full, [base ^ a0 ^ shift ^ v for v in v0], [base ^ v for v in v0])
            entries_ok &= all(abs(v) == 1 for row in m for v in row)
            table_ok &= m == predicted_four(terms, lift, c, high_input, sign)
            spectrum_ok &= charpoly(m) == charpoly(partner)
            n64 = nullity(m)
            null64 += n64
            nullities.append(n64)
            d = signed_equivalence(m, partner)
            signed_ok &= d is not None
            if d is None:
                kernel_ok = False
            else:
                for vec in kernel(partner):
                    image = [d[j] * vec[j] for j in range(4)]
                    kernel_ok &= all(sum(m[i][j] * image[j] for j in range(4)) == 0 for i in range(4))
            kernel_ok &= n64 == nullity(partner)
    return {
        "entries_pm1": entries_ok,
        "table_matches_prediction": table_ok,
        "signed_equivalent_to_32d": signed_ok,
        "gram_charpoly_matches_32d": spectrum_ok,
        "kernel_reconstructed": kernel_ok,
        "nullity_64": null64,
        "nullity_32": null32,
        "block_nullities": nullities,
    }


def eight_term_blocks(terms: tuple[int, ...], lift: str) -> dict[str, Any]:
    """L4 for (O, O) or (O, -O): eight 8 x 8 blocks on c + V0 + <32>."""
    full = operator(terms, lift)
    full32 = operator32(terms)
    a0 = terms[0]
    v0 = span((a0 ^ terms[1], a0 ^ terms[2]))
    w = span((a0 ^ terms[1], a0 ^ terms[2], HALF))
    entries_ok = gram_even = doubled = True
    nullities = []
    for c in cosets(w, DIM):
        m = block(full, [c ^ a0 ^ v for v in w], [c ^ v for v in w])
        partner = block(full32, [c ^ a0 ^ v for v in v0], [c ^ v for v in v0])
        doubled &= charpoly(m) == doubled_charpoly(partner)
        entries_ok &= all(abs(v) == 1 for row in m for v in row)
        g = gram(m)
        gram_even &= all(g[i][j] % 2 == 0 for i in range(8) for j in range(8))
        nullities.append(nullity(m))
    return {
        "entries_pm1": entries_ok,
        "gram_even_identity": gram_even,
        "gram_doubled_32d": doubled,
        "block_nullities": nullities,
        "nullity_64": sum(nullities),
    }


def doubled_charpoly(partner: Matrix) -> list[int]:
    """L8: the coefficients of (16 char(B^T B)(lambda / 2))^2, lowest degree first."""
    coeffs = charpoly(partner)
    scaled = flint.fmpz_poly([c * 2 ** (4 - i) for i, c in enumerate(coeffs)])
    return [int(c) for c in (scaled * scaled).coeffs()]


def lattice_index(columns: list[list[int]]) -> int:
    """The index of the lattice spanned by the columns in its saturation: the product of the Smith invariants."""
    if not columns:
        return 1
    rows = len(columns[0])
    snf = flint.fmpz_mat([[col[i] for col in columns] for i in range(rows)]).snf()
    index = 1
    for k in range(len(columns)):
        index *= int(snf[k, k])
    require(index > 0, "a kernel basis that is not independent")
    return index


def fold_parity(terms: tuple[int, ...], lift: str) -> dict[str, int]:
    """L7: rank r of the integer kernel K and log2 [sat(F K) : F K] = log2 index(F K) - log2 index(K)."""
    basis = kernel(operator(terms, lift))
    f = fold_matrix(HALF)
    folded = [[sum(f[i][j] * vec[j] for j in range(DIM)) for i in range(DIM)] for vec in basis]
    ratio = Fraction(lattice_index(folded), lattice_index(basis))
    require(
        ratio.denominator == 1 and ratio.numerator & (ratio.numerator - 1) == 0, "a fold index that is no power of 2"
    )
    return {"rank": len(basis), "log2_index": ratio.numerator.bit_length() - 1}


def fold_matrix(n: int) -> Matrix:
    f = [[0] * (2 * n) for _ in range(2 * n)]
    for i in range(n):
        f[i][i] = f[i][n + i] = f[n + i][i] = 1
        f[n + i][n + i] = -1
    return f


def fold_report(terms: tuple[int, ...], lift: str) -> dict[str, Any]:
    """L5: F L F^(-1) = F L F / 2, its integrality and whether it splits into the u + v and u - v halves."""
    f = flint.fmpz_mat(fold_matrix(HALF))
    product = f * flint.fmpz_mat(operator(terms, lift)) * f
    entries = [[int(product[i, j]) for j in range(DIM)] for i in range(DIM)]
    off = [entries[i][j] for i in range(HALF) for j in range(HALF, DIM)]
    off += [entries[i][j] for i in range(HALF, DIM) for j in range(HALF)]
    return {"integral_identity": all(v % 2 == 0 for row in entries for v in row), "splits": all(v == 0 for v in off)}


def two_flat_operands() -> list[tuple[int, int, int, int]]:
    out = []
    for a, b, c in itertools.combinations(range(1, HALF), 3):
        d = a ^ b ^ c
        if d > c:
            out.append((a, b, c, d))
    return out


def shared_kernel(terms: tuple[int, ...]) -> bool:
    """L9: every kernel vector of L_(O, 0) lies in the kernels of L_(0, O), L_(O, O) and L_(O, -O)."""
    basis = kernel(operator(terms, "O0"))
    for lift in ("0O", "OpO", "OmO"):
        m = operator(terms, lift)
        if any(any(sum(m[i][j] * vec[j] for j in range(DIM)) for i in range(DIM)) for vec in basis):
            return False
    return True


def census_item(terms: tuple[int, int, int, int]) -> dict[str, Any]:
    lo = four_term_blocks(terms, "O0")
    hi = four_term_blocks(terms, "0O")
    plus = eight_term_blocks(terms, "OpO")
    minus = eight_term_blocks(terms, "OmO")
    l3 = all(
        r["gram_charpoly_matches_32d"]
        and r["signed_equivalent_to_32d"]
        and r["kernel_reconstructed"]
        and r["nullity_64"] == 2 * r["nullity_32"]
        for r in (lo, hi)
    )
    return {
        "L1": lo["entries_pm1"] and lo["table_matches_prediction"],
        "L2": hi["entries_pm1"] and hi["table_matches_prediction"],
        "L1_signed": lo["signed_equivalent_to_32d"],
        "L2_signed": hi["signed_equivalent_to_32d"],
        "L9": shared_kernel(terms),
        "L3": l3,
        "L4": plus["entries_pm1"]
        and plus["gram_even_identity"]
        and minus["entries_pm1"]
        and minus["gram_even_identity"],
        "L8": plus["gram_doubled_32d"] and minus["gram_doubled_32d"],
        "L7": {lift: fold_parity(terms, lift) for lift in ("O0", "0O", "OpO", "OmO")},
        "fold_OpO": fold_report(terms, "OpO"),
        "fold_OmO": fold_report(terms, "OmO"),
        "nullity_32": lo["nullity_32"],
        "nullity_OpO": plus["nullity_64"],
        "nullity_OmO": minus["nullity_64"],
    }


def build_fold_dets() -> dict[str, int]:
    return {"Z32": int(flint.fmpz_mat(fold_matrix(16)).det()), "Z64": int(flint.fmpz_mat(fold_matrix(HALF)).det())}


def build() -> dict[str, Any]:
    record: dict[str, Any] = {"fold_det": build_fold_dets(), "operands": {}, "shared_kernel": {}}
    for name, terms in pft.OPERANDS.items():
        record["operands"][name] = {
            "terms": list(terms),
            "O0": four_term_blocks(terms, "O0") | {"fold_parity": fold_parity(terms, "O0")},
            "0O": four_term_blocks(terms, "0O") | {"fold_parity": fold_parity(terms, "0O")},
            "OpO": eight_term_blocks(terms, "OpO")
            | {"fold": fold_report(terms, "OpO"), "fold_parity": fold_parity(terms, "OpO")},
            "OmO": eight_term_blocks(terms, "OmO")
            | {"fold": fold_report(terms, "OmO"), "fold_parity": fold_parity(terms, "OmO")},
        }
    for name, terms in pft.OPERANDS.items():
        record["shared_kernel"][name] = shared_kernel(terms)
    operands = two_flat_operands()
    require(len(operands) == 1085, f"{len(operands)} pure two-flat operands, expected 1085")
    rows = parallel.ordered_map(census_item, operands)
    folds = Counter(
        (
            r["fold_OpO"]["integral_identity"],
            r["fold_OpO"]["splits"],
            r["fold_OmO"]["integral_identity"],
            r["fold_OmO"]["splits"],
        )
        for r in rows
    )
    nullities = Counter((r["nullity_32"], r["nullity_OpO"], r["nullity_OmO"]) for r in rows)
    record["census"] = {
        "operands": len(rows),
        "L1_holds": sum(r["L1"] for r in rows),
        "L2_holds": sum(r["L2"] for r in rows),
        "L1_signed_equivalent": sum(r["L1_signed"] for r in rows),
        "L2_signed_equivalent": sum(r["L2_signed"] for r in rows),
        "L9_holds": sum(r["L9"] for r in rows),
        "L3_holds": sum(r["L3"] for r in rows),
        "L4_holds": sum(r["L4"] for r in rows),
        "L8_holds": sum(r["L8"] for r in rows),
        "L7_OpO_OmO_index_2_to_rank": sum(
            all(r["L7"][lift]["log2_index"] == r["L7"][lift]["rank"] for lift in ("OpO", "OmO")) for r in rows
        ),
        "L7_rank_log2_index": {
            lift: [
                [list(k), v]
                for k, v in sorted(Counter((r["L7"][lift]["rank"], r["L7"][lift]["log2_index"]) for r in rows).items())
            ]
            for lift in ("O0", "0O", "OpO", "OmO")
        },
        "fold_integral_splits_OpO_OmO": [[list(k), v] for k, v in sorted(folds.items())],
        "nullity_32_OpO_OmO": [[list(k), v] for k, v in sorted(nullities.items())],
        "plus_minus_differ": sum(r["nullity_OpO"] != r["nullity_OmO"] for r in rows),
    }
    return record


def self_test() -> None:
    terms = pft.OPERANDS["B12"]

    def mutated(a: int, x: int) -> int:
        return -sign32(a, x) if (a, x) == (1, 2) else sign32(a, x)

    require(four_term_blocks(terms, "O0")["table_matches_prediction"], "L1 control: the true signs fail")
    require(not four_term_blocks(terms, "O0", mutated)["table_matches_prediction"], "L6: a negated s(1, 2) passes L1")
    for lift in ("O0", "OpO", "OmO"):
        scaled = operator(terms, lift, scale=2)
        require(any(abs(v) == 2 for row in scaled for v in row), f"L6: coefficient 2 keeps every entry of {lift} +-1")
    a0 = terms[0]
    v0 = span((a0 ^ terms[1], a0 ^ terms[2]))
    partner = block(operator32(terms), [a0 ^ v for v in v0], v0)
    require(signed_equivalence(partner, partner) == [1, 1, 1, 1], "L6 control: a block is not its own signed copy")
    bad = [[2 * v if (i, j) == (0, 0) else v for j, v in enumerate(row)] for i, row in enumerate(partner)]
    require(signed_equivalence(bad, partner) is None, "L6: an entry 2 still reads as a signed copy")
    require(shared_kernel(terms), "L9 control: B12 fails")
    other = kernel(operator(pft.OPERANDS["C8"], "O0"))
    m_b12 = operator(terms, "O0")
    require(
        any(any(sum(m_b12[i][j] * vec[j] for j in range(DIM)) for i in range(DIM)) for vec in other),
        "L9: the containment test accepts another operand's kernel",
    )
    require(lattice_index([[2, 0], [0, 1]]) == 2, "L7: the Smith index misses a factor 2")
    blocks = [block(operator32(terms), [c ^ a0 ^ v for v in v0], [c ^ v for v in v0]) for c in cosets(v0, HALF)]
    spectra = {tuple(charpoly(b)) for b in blocks}
    require(len(spectra) > 1, "L8 control: every partner block has one spectrum")
    require(
        any(doubled_charpoly(b) != doubled_charpoly(blocks[0]) for b in blocks),
        "L8: a wrong partner coset passes",
    )
    require(int(flint.fmpz_mat(fold_matrix(1)).det()) == -2, "the fold on Z^2 has det -2")
    print("self-test passed")


def main() -> None:
    parser = argparse.ArgumentParser(description="Four-term A_5 blocks lifted to A_6 (MATH-332).")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    text = json.dumps(build(), indent=1, sort_keys=True) + "\n"
    if args.out:
        args.out.write_text(text)
    else:
        require(args.check.read_text() == text, f"{args.check} differs from a fresh build")
        print("check passed")


if __name__ == "__main__":
    main()
