"""Exact block form of tr M_a^2 on A_5 and the bounds of the four-block proof sketch that R <= 88.

For a in A_5 (d = 32, cd_core.cd_sign) with left multiplication L_a and M_a = L_a^T L_a, tr M_a^2 is an integer quartic
form. PREDICTIONS.md beside the record states the sketch's steps, the predictions Q1 to Q4 and their falsifiers; this
script decides them.

1. Expand tr M_a^2 into monomials from tr(L_m^T L_n L_p^T L_r) and subtract 32 |a|^4, giving F.
2. Q1: F has no monomial with a_0 or a_16 (BCDI Lemma 3.5 with Proposition 3.10).
3. Q2: on the blocks x = a[0:8], Y = a[8:16], z = a[16:24], W = a[24:32], every monomial of F touches at most two blocks
   or all four once each.
4. Q3: the four-block part against the octonion associator form <(e_i e_j) e_k - e_i (e_j e_k), e_l>.
5. Q4: L-BFGS maxima of F, of the pair part P and of the four-block part G on the unit sphere of the complement of
   C_5 = span(e_0, e_16), from deterministic starts, with the best points rounded and evaluated in exact rationals.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import sys
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Any

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))
from cd_left_gram_spectrum import left_matrix, table_for  # noqa: E402

import parallel  # noqa: E402
from cd_core import cd_sign  # noqa: E402

DIM = 32
BLOCK = 8
COMPLEMENT = tuple(i for i in range(DIM) if i not in (0, 16))
BOUNDS = {"F": 56, "P": 32, "G": 24}
PERTURB = 1e-3
REACH_TOL = 1e-6
EXCESS_TOL = 1e-9
CERT_SCALE = 2**24
# The best point's last bits and the count of starts within REACH_TOL of a bound follow the platform's end points
# (a saddle start can converge on one machine and stall on another); the replay checks them through the verdicts.
PLATFORM_KEYS = frozenset({"certificate", "reach_bound"})
RECORD = ROOT / "docs/evidence/cd-alternativity-four-block/record.json"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


@cache
def basis_left(dim: int) -> np.ndarray:
    """L_m for every basis unit e_m, stacked: shape (dim, dim, dim), integer entries."""
    table = table_for(dim).astype(np.int64)
    eye = np.eye(dim, dtype=np.int64)
    out: np.ndarray = np.stack([left_matrix(table, eye[m]) for m in range(dim)])
    return out


@cache
def trace_tensor(dim: int) -> np.ndarray:
    """T[m, n, p, r] = tr(L_m^T L_n L_p^T L_r), so tr M_a^2 = sum T a_m a_n a_p a_r; exact in float64 since every
    entry is an integer of size at most dim."""
    left = basis_left(dim).astype(np.float64)
    gram = np.einsum("mki,nkj->mnij", left, left).reshape(dim * dim, dim * dim)
    flipped = np.einsum("mki,nkj->mnji", left, left).reshape(dim * dim, dim * dim)
    tensor = gram @ flipped.T
    rounded = np.rint(tensor)
    require(bool(np.all(rounded == tensor)) and float(np.max(np.abs(rounded))) <= dim, "non-integer trace tensor")
    out: np.ndarray = rounded.astype(np.int64).reshape(dim, dim, dim, dim)
    return out


@cache
def monomials(dim: int) -> dict[tuple[int, ...], int]:
    """The coefficient of each monomial a_i a_j a_k a_l (i <= j <= k <= l) of F = tr M_a^2 - dim |a|^4."""
    tensor = trace_tensor(dim)
    idx = np.indices((dim,) * 4).reshape(4, -1).T
    keys = np.sort(idx, axis=1)
    code = ((keys[:, 0] * dim + keys[:, 1]) * dim + keys[:, 2]) * dim + keys[:, 3]
    sums = np.bincount(code, weights=tensor.reshape(-1).astype(np.float64), minlength=dim**4)
    coeff = np.rint(sums).astype(np.int64)
    i, j = np.triu_indices(dim)
    np.subtract.at(coeff, ((i * dim + i) * dim + j) * dim + j, np.where(i == j, dim, 2 * dim))
    out: dict[tuple[int, ...], int] = {}
    for c in np.flatnonzero(coeff):
        key = (int(c) // dim**3, int(c) // dim**2 % dim, int(c) // dim % dim, int(c) % dim)
        out[key] = int(coeff[c])
    return out


def blocks_of(key: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(sorted(i // BLOCK for i in key))


def associator_tensor() -> np.ndarray:
    """A[i, j, k, l] = <(e_i e_j) e_k - e_i (e_j e_k), e_l> on the octonions (cd_core.cd_sign at d = 8)."""
    left = basis_left(BLOCK)
    eye = np.eye(BLOCK, dtype=np.int64)
    out = np.zeros((BLOCK,) * 4, dtype=np.int64)
    for i, j, k in itertools.product(range(BLOCK), repeat=3):
        ij = left[i] @ eye[j]
        jk = left[j] @ eye[k]
        out[i, j, k] = np.tensordot(ij, left, axes=(0, 0)) @ eye[k] - left[i] @ jk
    return out


def four_block_tensor(terms: dict[tuple[int, ...], int]) -> np.ndarray:
    out = np.zeros((BLOCK,) * 4, dtype=np.int64)
    for key, c in terms.items():
        if blocks_of(key) == (0, 1, 2, 3):
            out[tuple(i % BLOCK for i in key)] = c
    return out


def match_associator(four: np.ndarray) -> dict[str, Any]:
    """The order of the arguments under which four is closest to a multiple c A of the associator form, by the exact
    least-squares residual sum (four - c A)^2 = |four|^2 - <four, A>^2 / |A|^2, with c and the residual."""
    assoc = associator_tensor()
    mask = four != 0
    total = int(np.sum(four * four))
    best: dict[str, Any] = {}
    for order in itertools.permutations(range(4)):
        moved = np.transpose(assoc, order)
        norm = int(np.sum(moved * moved))
        inner = int(np.sum(four * moved))
        residual = Fraction(total) - Fraction(inner * inner, norm)
        if not best or residual < best["residual"]:
            best = {"order": list(order), "scale": Fraction(inner, norm), "residual": residual}
    return {
        "order": best["order"],
        "scale": str(best["scale"]),
        "residual": str(best["residual"]),
        "u_or_v_terms": int(
            np.count_nonzero(mask[:, 0, :, :]) + np.count_nonzero(mask[:, :, :, 0]) - np.count_nonzero(mask[:, 0, :, 0])
        ),
        "x_or_z_real_terms": int(
            np.count_nonzero(mask[0]) + np.count_nonzero(mask[:, :, 0, :]) - np.count_nonzero(mask[0, :, 0, :])
        ),
    }


Poly = dict[tuple[int, ...], int]


def poly_mul(p: Poly, q: Poly) -> Poly:
    out: Poly = {}
    for kp, cp in p.items():
        for kq, cq in q.items():
            key = tuple(sorted(kp + kq))
            out[key] = out.get(key, 0) + cp * cq
    return {k: c for k, c in out.items() if c}


def poly_add(*terms: tuple[int, Poly]) -> Poly:
    out: Poly = {}
    for scale, p in terms:
        for k, c in p.items():
            out[k] = out.get(k, 0) + scale * c
    return {k: c for k, c in out.items() if c}


def dot(b1: int, b2: int) -> Poly:
    """<p, q> of the imaginary parts of blocks b1 and b2."""
    return {tuple(sorted((BLOCK * b1 + i, BLOCK * b2 + i))): 1 for i in range(1, BLOCK)}


def real(b: int) -> Poly:
    return {(BLOCK * b,): 1}


def associator_poly() -> Poly:
    """<[x, y, z], w> with x, y, z, w the imaginary parts of the four blocks."""
    assoc = associator_tensor()
    out: Poly = {}
    for i, j, k, m in zip(*np.nonzero(assoc), strict=True):
        key = (int(i), BLOCK + int(j), 2 * BLOCK + int(k), 3 * BLOCK + int(m))
        out[key] = out.get(key, 0) + int(assoc[i, j, k, m])
    return out


def invariant_form() -> dict[str, Poly]:
    """F on the complement of C_5 as six pair terms and one four-block term, in blocks x, Y = u + y, z, W = v + w."""
    x, y, z, w, u, v = 0, 1, 2, 3, 1, 3
    sq = {b: dot(b, b) for b in range(4)}
    pair = {
        "xY": poly_add((64, poly_mul(sq[x], sq[y])), (-64, poly_mul(dot(x, y), dot(x, y)))),
        "xz": poly_add((96, poly_mul(sq[x], sq[z])), (-96, poly_mul(dot(x, z), dot(x, z)))),
        "xW": poly_add(
            (32, poly_mul(sq[x], sq[w])),
            (64, poly_mul(dot(x, w), dot(x, w))),
            (96, poly_mul(poly_mul(real(v), real(v)), sq[x])),
        ),
        "Yz": poly_add(
            (32, poly_mul(sq[y], sq[z])),
            (64, poly_mul(dot(y, z), dot(y, z))),
            (96, poly_mul(poly_mul(real(u), real(u)), sq[z])),
        ),
        "YW": poly_add(
            (96, poly_mul(sq[y], sq[w])),
            (-96, poly_mul(dot(y, w), dot(y, w))),
            (96, poly_mul(poly_mul(real(u), real(u)), sq[w])),
            (96, poly_mul(poly_mul(real(v), real(v)), sq[y])),
            (-192, poly_mul(poly_mul(real(u), real(v)), dot(y, w))),
        ),
        "zW": poly_add((64, poly_mul(sq[z], sq[w])), (-64, poly_mul(dot(z, w), dot(z, w)))),
    }
    four = poly_add(
        (64, associator_poly()),
        (64, poly_mul(dot(x, z), dot(y, w))),
        (-384, poly_mul(dot(x, w), dot(y, z))),
        (128, poly_mul(dot(x, y), dot(z, w))),
        (-192, poly_mul(poly_mul(real(u), real(v)), dot(x, z))),
    )
    return {**pair, "xYzW": four}


def reduced_blocks() -> dict[str, Any]:
    """B(x, z)[j, l], the coefficient of Y_j W_l in the four-block term over 64, at x = e_1 and z = e_1 (D) or e_2 (N).
    B(cos t e_1 + ..., ) = cos t D + sin t N splits into blocks on the index sets below, and the largest singular
    value of each block is at most 6, with equality only in the block {1, 2} at sin^2 t = 1."""
    four = four_block_tensor(monomials(DIM))
    eye = np.eye(BLOCK, dtype=np.int64)
    d_mat = np.einsum("ijkl,i,k->jl", four, eye[1], eye[1])
    n_mat = np.einsum("ijkl,i,k->jl", four, eye[1], eye[2])
    require(bool(np.all(d_mat % 64 == 0)) and bool(np.all(n_mat % 64 == 0)), "B is not a multiple of 64")
    d_mat, n_mat = d_mat // 64, n_mat // 64
    parts = [[0], [3], [1, 2], [4, 7], [5, 6]]
    mask = np.zeros((BLOCK, BLOCK), dtype=bool)
    for part in parts:
        mask[np.ix_(part, part)] = True
    off_block = int(np.count_nonzero(d_mat[~mask]) + np.count_nonzero(n_mat[~mask]))
    blocks = {
        ",".join(map(str, part)): {"D": d_mat[np.ix_(part, part)].tolist(), "N": n_mat[np.ix_(part, part)].tolist()}
        for part in parts
    }
    # Block {1, 2}: M = [[-3c, 2s], [-6s, c]]; with t = s^2, |M|_F^2 = 10 + 30 t and det M = 15 t - 3, and
    # sigma_max^2 <= 36 iff 36 - |M|_F^2 / 2 >= 0 and 1296 - 36 |M|_F^2 + det^2 >= 0, which is 45 (5t - 21)(t - 1).
    key = blocks["1,2"]
    require(key["D"] == [[-3, 0], [0, 1]] and key["N"][0][0] == key["N"][1][1] == 0, "block {1, 2} changed shape")
    exact = all(
        1296 - 36 * frob + det * det == 45 * (5 * t - 21) * (t - 1) and 36 - frob / 2 > 0
        for t in (Fraction(0), Fraction(1, 2), Fraction(1), Fraction(2))
        for frob, det in [
            (
                sum(Fraction(dv) ** 2 * (1 - t) for row in key["D"] for dv in row)
                + sum(Fraction(nv) ** 2 * t for row in key["N"] for nv in row),
                Fraction(-3) * (1 - t) - Fraction(key["N"][0][1] * key["N"][1][0]) * t,
            )
        ]
    )
    thetas = np.linspace(0.0, 2 * math.pi, 7201)
    stack = np.cos(thetas)[:, None, None] * d_mat + np.sin(thetas)[:, None, None] * n_mat
    sup = float(np.max(np.linalg.svd(stack, compute_uv=False)))
    return {"blocks": blocks, "off_block_entries": off_block, "block_12_identity": exact, "sup_sigma_grid": sup}


def symmetric(terms: dict[tuple[int, ...], int], keep: Any) -> np.ndarray:
    """The symmetric tensor on the complement coordinates of the kept monomials, as a (30^2, 30^2) matrix."""
    n = len(COMPLEMENT)
    where = {c: i for i, c in enumerate(COMPLEMENT)}
    out = np.zeros((n,) * 4)
    for key, c in terms.items():
        if not keep(key):
            continue
        local = tuple(where[i] for i in key)
        perms = set(itertools.permutations(local))
        for perm in perms:
            out[perm] = c / len(perms)
    return out.reshape(n * n, n * n)


def value_and_gradient(x: np.ndarray, sym: np.ndarray) -> tuple[float, np.ndarray]:
    n = x.shape[0]
    norm2 = float(x @ x)
    outer = np.outer(x, x).reshape(-1)
    inner = (sym @ outer).reshape(n, n)
    value = float(outer @ sym @ outer)
    grad = 4 * inner @ x
    return value / norm2**2, grad / norm2**2 - 4 * value * x / norm2**3


def search_item(item: tuple[str, np.ndarray]) -> tuple[float, list[float]]:
    name, start = item
    sym = forms()[name]

    def objective(x: np.ndarray) -> tuple[float, np.ndarray]:
        value, grad = value_and_gradient(x, sym)
        return -value, -grad

    result = minimize(
        objective, start, jac=True, method="L-BFGS-B", options={"maxiter": 5000, "gtol": 1e-13, "ftol": 1e-16}
    )
    point = result.x / np.linalg.norm(result.x)
    value = -float(result.fun)
    require(math.isfinite(value), "a nonfinite end value")
    return value, point.tolist()


@cache
def forms() -> dict[str, np.ndarray]:
    terms = monomials(DIM)
    return {
        "F": symmetric(terms, lambda key: True),
        "P": symmetric(terms, lambda key: blocks_of(key) != (0, 1, 2, 3)),
        "G": symmetric(terms, lambda key: blocks_of(key) == (0, 1, 2, 3)),
    }


def starts() -> list[np.ndarray]:
    """Every two-blade (e_i +- e_j)/sqrt 2 and every equal-weight four-blade with one unit in each block, first sign +1,
    on the complement, each perturbed by 1e-3 cos(s (k + 1)) for start s and coordinate k."""
    n = len(COMPLEMENT)
    where = {c: i for i, c in enumerate(COMPLEMENT)}
    vectors: list[np.ndarray] = []
    for i, j in itertools.combinations(range(n), 2):
        for sign in (1.0, -1.0):
            v = np.zeros(n)
            v[i], v[j] = 1.0, sign
            vectors.append(v)
    per_block = [[c for c in COMPLEMENT if c // BLOCK == b] for b in range(4)]
    for support in itertools.product(*per_block):
        for signs in itertools.product((1.0, -1.0), repeat=3):
            v = np.zeros(n)
            for c, s in zip(support, (1.0, *signs), strict=True):
                v[where[c]] = s
            vectors.append(v)
    stacked = np.stack(vectors)
    shift = PERTURB * np.cos(np.arange(len(vectors))[:, None] * (np.arange(n) + 1.0)[None, :])
    return list(stacked / np.linalg.norm(stacked, axis=1, keepdims=True) + shift)


def exact_form(terms: dict[tuple[int, ...], int], keep: Any, point: list[float]) -> dict[str, Any]:
    """The kept part at the point rounded to the grid of step 2^-24, divided by |a|^4, in exact arithmetic."""
    full = [0] * DIM
    for c, x in zip(COMPLEMENT, point, strict=True):
        full[c] = round(x * CERT_SCALE)
    total = sum(c * math.prod(full[i] for i in key) for key, c in terms.items() if keep(key))
    value = Fraction(total, sum(x * x for x in full) ** 2)
    return {
        "numerators": [full[c] for c in COMPLEMENT],
        "value": f"{value.numerator}/{value.denominator}",
        "value_float": float(value),
    }


KEEPS: dict[str, Any] = {
    "F": lambda key: True,
    "P": lambda key: blocks_of(key) != (0, 1, 2, 3),
    "G": lambda key: blocks_of(key) == (0, 1, 2, 3),
}


def search() -> dict[str, Any]:
    terms = monomials(DIM)
    keeps = KEEPS
    vectors = starts()
    out: dict[str, Any] = {"starts": len(vectors)}
    for name, keep in keeps.items():
        results = parallel.ordered_map(search_item, [(name, v) for v in vectors])
        values = [r[0] for r in results]
        best = int(np.argmax(values))
        bound = BOUNDS[name]
        cert = exact_form(terms, keep, results[best][1])
        out[name] = {
            "bound": bound,
            "max": float(values[best]),
            "max_excess": float(max(values) - bound),
            "above_bound": sum(1 for v in values if v > bound + EXCESS_TOL),
            "reach_bound": sum(1 for v in values if abs(v - bound) <= REACH_TOL),
            "certificate": cert,
            "certificate_above_bound": Fraction(cert["value"]) > bound,
        }
    return out


def exact_part() -> dict[str, Any]:
    terms = monomials(DIM)
    pattern: dict[str, int] = {}
    for key in terms:
        touched = blocks_of(key)
        label = "".join("xYzW"[b] for b in touched)
        pattern[label] = pattern.get(label, 0) + 1
    with_c = sum(1 for key in terms if 0 in key or 16 in key)
    three = sum(1 for key in terms if len(set(blocks_of(key))) == 3)
    match = match_associator(four_block_tensor(terms))
    restricted = {k: c for k, c in terms.items() if 0 not in k and 16 not in k}
    form = invariant_form()
    identity = poly_add(*((1, p) for p in form.values())) == restricted
    by_part = all(
        {k: c for k, c in restricted.items() if "".join("xYzW"[b] for b in sorted(set(blocks_of(k)))) == name} == p
        for name, p in form.items()
    )
    return {
        "invariant_identity": identity and by_part,
        "reduced": reduced_blocks(),
        "monomials": len(terms),
        "monomials_with_c5": with_c,
        "monomials_on_three_blocks": three,
        "four_block_monomials": sum(1 for key in terms if blocks_of(key) == (0, 1, 2, 3)),
        "block_patterns": dict(sorted(pattern.items())),
        "associator": match,
    }


def recheck_certificates(record: dict[str, Any]) -> None:
    """Each stored certificate re-evaluated in integers from its numerators: its value, its flag and its float."""
    terms = monomials(DIM)
    for name, keep in KEEPS.items():
        part = record["search"][name]
        cert = part["certificate"]
        require(len(cert["numerators"]) == len(COMPLEMENT), f"certificate length of {name}")
        full = [0] * DIM
        for c, x in zip(COMPLEMENT, cert["numerators"], strict=True):
            require(isinstance(x, int) and not isinstance(x, bool), f"certificate entry of {name}")
            full[c] = x
        norm2 = sum(x * x for x in full)
        require(norm2 > 0, f"zero certificate of {name}")
        value = Fraction(sum(c * math.prod(full[i] for i in key) for key, c in terms.items() if keep(key)), norm2**2)
        require(f"{value.numerator}/{value.denominator}" == cert["value"], f"certificate value of {name}")
        require(part["certificate_above_bound"] == (value > part["bound"]), f"certificate flag of {name}")
        require(cert["value_float"] == float(value), f"certificate float of {name}")
        require(
            abs(float(value) - part["max"]) <= 1e-6 * part["bound"], f"certificate of {name} is not the search's best"
        )


def verdicts(record: dict[str, Any]) -> dict[str, bool]:
    exact, found = record["exact"], record["search"]
    assoc = exact["associator"]
    bounded = {
        name: found[name]["bound"] == bound
        and found["starts"] >= 1
        and isinstance(found[name]["max_excess"], float)
        and math.isfinite(found[name]["max_excess"])
        and found[name]["above_bound"] == 0
        and found[name]["max_excess"] <= EXCESS_TOL
        and found[name]["certificate_above_bound"] is False
        and Fraction(found[name]["certificate"]["value"]) <= bound
        and found[name]["reach_bound"] >= 1
        for name, bound in BOUNDS.items()
    }
    return {
        "Q1": exact["monomials_with_c5"] == 0,
        "Q2": exact["monomials_on_three_blocks"] == 0,
        "Q3": assoc["residual"] == "0" and abs(Fraction(assoc["scale"])) == 192 and assoc["u_or_v_terms"] == 0,
        "Q4_G": bounded["G"],
        "Q4_P": bounded["P"],
        "Q4_F": bounded["F"],
        "E1_invariant_identity": exact["invariant_identity"],
        "E2_reduced_bound": exact["reduced"]["off_block_entries"] == 0
        and exact["reduced"]["block_12_identity"]
        and exact["reduced"]["sup_sigma_grid"] <= 6 + 1e-12,
    }


def build() -> dict[str, Any]:
    record: dict[str, Any] = {"dim": DIM, "exact": exact_part(), "search": search()}
    record["verdicts"] = verdicts(record)
    return record


def self_test() -> None:
    eight = monomials(8)
    require(not eight, "tr M_a^2 = 8 |a|^4 fails on the octonions")
    sixteen = monomials(16)
    require(all(0 not in key and 8 not in key for key in sixteen), "F at d = 16 depends on C_4")
    witness = np.zeros(DIM, dtype=np.int64)
    for i, s in ((1, 1), (10, 1), (18, 1), (25, -1)):
        witness[i] = s
    gram = sum(witness[m] * basis_left(DIM)[m] for m in range(DIM))
    m_a = gram.T @ gram
    direct = int(np.trace(m_a @ m_a))
    terms = monomials(DIM)
    poly = sum(c * math.prod(int(witness[i]) for i in key) for key, c in terms.items()) + DIM * 16
    require(direct == 88 * 16 == poly, f"witness: direct {direct}, polynomial {poly}")
    table = table_for(DIM)
    require(
        all(int(table[p, q]) == cd_sign(DIM, p, q) for p in range(DIM) for q in range(DIM)), "table against cd_core"
    )
    sym = forms()["F"]
    point = np.cos(np.arange(len(COMPLEMENT)) + 0.5)
    _, grad = value_and_gradient(point, sym)
    step = 1e-5
    for k in range(len(COMPLEMENT)):
        shift = np.zeros(len(COMPLEMENT))
        shift[k] = step
        diff = (value_and_gradient(point + shift, sym)[0] - value_and_gradient(point - shift, sym)[0]) / (2 * step)
        require(abs(diff - grad[k]) <= 1e-5 * max(1.0, abs(diff)), f"gradient at coordinate {k}")
    assoc = associator_tensor()
    require(int(np.count_nonzero(assoc[0])) == 0 and int(np.count_nonzero(assoc[1, 2, 4])) == 1, "associator table")


def write(record: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")


def compare(new: Any, old: Any, where: str = "") -> None:
    if isinstance(old, dict):
        require(isinstance(new, dict) and set(new) == set(old), f"keys differ at {where}")
        for key in old:
            if key in PLATFORM_KEYS and where.startswith(".search"):
                continue
            compare(new[key], old[key], f"{where}.{key}")
    elif isinstance(old, bool) or isinstance(new, bool):
        require(new is old, f"value differs at {where}")
    elif isinstance(old, float):
        require(isinstance(new, float) and abs(new - old) <= 1e-6 * max(1.0, abs(old)), f"value differs at {where}")
    else:
        require(new == old, f"value differs at {where}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path, nargs="?", const=RECORD)
    mode.add_argument("--replay-full", type=Path, nargs="?", const=RECORD)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
        print("self-test passed")
        return 0
    if args.out:
        self_test()
        write(build(), args.out)
        print(f"wrote {args.out}")
        return 0
    path = args.check or args.replay_full
    stored = json.loads(path.read_text())
    require(stored.get("dim") == DIM, "the record is not of A_5")
    require(verdicts(stored) == stored["verdicts"], "the stored verdicts differ from the stored values")
    recheck_certificates(stored)
    compare(exact_part(), stored["exact"], ".exact")
    if args.replay_full:
        fresh = {"dim": DIM, "exact": stored["exact"], "search": search()}
        compare(fresh["search"], stored["search"], ".search")
        require(verdicts(fresh) == stored["verdicts"], "the fresh search changes a verdict")
        print(f"{path} replays in full")
    else:
        print(f"{path} replays its exact part")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
