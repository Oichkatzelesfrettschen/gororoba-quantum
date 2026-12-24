"""Exact free-fermion reference for quantum energy teleportation against distance on an open Ising chain.

Model. N sites, H = -h sum_n Z_n + 2k sum_n X_n X_{n+1} + c_N, with the constant c_N placing the ground energy
at zero. N = 2 is the minimal model of scripts/qet_two_qubit_reference.py. The chain is the transverse-field
Ising chain with coupling J = 2k, critical at g = h/(2k) = 1. Sites are 0-indexed and Z|0> = |0>.

Protocol. Alice measures X_a with outcome mu = +-1 (projector P_mu = (1 + mu X_a)/2) and Bob rotates site b by
U_mu = exp(-i phi_mu Y_b / 2). E_A is the mean energy the measurement injects, E_B(a, b) the mean energy the
optimal rotation removes, and E_A - E_B the total energy after the protocol.

Source. The full text of the protocol's paper (Hotta, arXiv:0803.0348) was not available when this module was
written, so no equation below is taken from it; the arXiv record identified the protocol. Derived here, each
checked against dense exact diagonalization:

- The ground state has a definite parity prod_n Z_n, so <X_a> = 0 and both outcomes have probability 1/2.
- E_A = h <Z_a>, because X_a H X_a = H + 2h Z_a and H|g> = 0.
- Terms of H away from sites a and b commute with U_mu and satisfy sum_mu P_mu T P_mu = T; the energy of
  branch mu is c_mu + C_mu cos(phi) + S_mu sin(phi), because H is linear in X_b and Z_b and the rotation mixes
  only those two. The optimum is phi_mu = atan2(-S_mu, -C_mu).
- With K_b the terms of H that touch b, C_b = -<K_b> and A_ab = h <Y_a Y_b> (from Q_b = (i/2)[Y_b, H] and
  H|g> = 0), E_B = sqrt(C_b^2 + A_ab^2) - C_b = A_ab^2 / (sqrt(C_b^2 + A_ab^2) + C_b), phi_mu = -mu atan2(A_ab, C_b).
  N = 2 gives C = (h^2 + 2k^2)/r and A = hk/r, the constants of the two-qubit script.
- A wrong-sign rotation ends at E_A + E_B (1 + 2 C_b / s) with s = sqrt(C_b^2 + A_ab^2); one angle for both
  outcomes extracts -(1 - cos(phi)) C_b, at most zero.

Free fermions. Jordan-Wigner Majorana operators c_{2j} = (prod_{l<j} Z_l) X_j and c_{2j+1} = (prod_{l<j} Z_l) Y_j
give Z_j = -i c_{2j} c_{2j+1} and X_j X_{j+1} = -i c_{2j+1} c_{2j+2}, so H = (i/4) sum A_jl c_j c_l with A real
antisymmetric. A couples even to odd indices through the lower bidiagonal matrix M (diagonal 2h, subdiagonal 4k).
The ground state is Gaussian with <c_j c_l> = delta_jl + i Gamma_jl, Gamma_(even,odd) = polar factor of M, and
c_N = (1/2) sum of the singular values of M. A Pauli string maps to a signed Majorana monomial, whose expectation
is a Pfaffian of the matching Gamma block (Wick). A lowest mode of the ordered phase below float
resolution can come back from the SVD with either orientation; the parity prod_n Z_n = +1 of the ground state
fixes it.
Every protocol energy is evaluated generically from Pauli sums; the closed forms above serve as cross-checks.

Arithmetic. float64 throughout; no random draw enters. Record values keep 10 significant digits. --check compares bytes
on the numeric path the record's environment names and applies the bounds of qet_chain_cross_path.py on any other.
The dense side applies the projector, the rotation and H to state vectors and minimizes Bob's angle numerically. It
shares H_FIELD, coupling(g), the Pauli letters, the rotation convention and the three-point sampling of a branch energy
in the angle with the free-fermion side, and takes the free-fermion angles only for its total-energy comparison.

    "$PYTHON" -B -W error scripts/qet_chain_reference.py --out docs/evidence/qet-chain-reference/record.json
    "$PYTHON" -B -W error scripts/qet_chain_reference.py --check docs/evidence/qet-chain-reference/record.json
    "$PYTHON" -B -W error scripts/qet_chain_reference.py --self-test
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import sys
from bisect import bisect_right
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
import scipy
from numpy._core._multiarray_umath import __cpu_dispatch__, __cpu_features__
from scipy.linalg import eigh
from scipy.optimize import minimize_scalar
from threadpoolctl import threadpool_info, threadpool_limits

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))

import qet_chain_cross_path as cross_path  # noqa: E402

from parallel import ordered_map  # noqa: E402

PauliString = tuple[tuple[int, int], ...]
PauliSum = dict[PauliString, complex]
Monomial = tuple[int, tuple[int, ...]]

X_LETTER, Y_LETTER, Z_LETTER = 1, 2, 3
H_FIELD = 1.0
PHASES = (("paramagnet", 2.0), ("critical", 1.0), ("ordered", 0.5))
TWO_QUBIT_COUPLINGS = (0.1, 0.25, 0.5, 1.0, 2.0)
CHAIN_LENGTH = 64
CRITICAL_LENGTHS = (96, 128, 192, 256)
DENSE_SIZES = ((12, True), (14, False))
CURVE_MAX_DISTANCE = 28
CRITICAL_LONG_WINDOW = (10, 28)
FIT_WINDOWS = {"paramagnet": (6, 20), "ordered": (4, 12), "critical": (4, 14)}
NOISE_FLOOR = 1e-10
NO_COMMUNICATION_ANGLES = (math.pi / 4, math.pi / 2, math.pi, -math.pi / 3)
AGREEMENT = 1e-10
CLOSED_FORM = 1e-12
IDENTITY_AT_LENGTH = 1e-11
PRUNE = 1e-15
SIGNIFICANT_DIGITS = 10

_I_POWER = (1 + 0j, 1j, -1 + 0j, -1j)
_PRODUCT = {
    (1, 1): (0, 0),
    (2, 2): (0, 0),
    (3, 3): (0, 0),
    (1, 2): (1, 3),
    (2, 1): (3, 3),
    (2, 3): (1, 1),
    (3, 2): (3, 1),
    (3, 1): (1, 2),
    (1, 3): (3, 2),
}
PAULI_MATRICES = {
    X_LETTER: np.array([[0, 1], [1, 0]], dtype=complex),
    Y_LETTER: np.array([[0, -1j], [1j, 0]], dtype=complex),
    Z_LETTER: np.array([[1, 0], [0, -1]], dtype=complex),
}


def require(condition: bool, message: str) -> None:
    """Raise on a failed check; an assert statement disappears under python -O."""
    if not condition:
        raise ValueError(message)


def blas_pools() -> list[dict[str, Any]]:
    """Library name, selected kernel core and thread count of each BLAS library loaded into this process."""
    pools = [
        {
            "library": str(pool["internal_api"]),
            "core": str(pool.get("architecture")),
            "threads": int(pool["num_threads"]),
        }
        for pool in threadpool_info()
        if pool["user_api"] == "blas"
    ]
    return sorted(pools, key=lambda pool: (pool["library"], pool["core"], pool["threads"]))


def blas_bound_holds(pools: Sequence[dict[str, Any]], system: str) -> bool:
    """Whether the listed BLAS libraries satisfy the one-thread bound on the platform named by sys.platform.

    An empty list is accepted on darwin alone, where the numpy wheels link Apple Accelerate and threadpoolctl lists
    no library; on every other platform an empty list means the bound reached nothing and the run stops.
    """
    if not pools:
        return system == "darwin"
    return all(pool["threads"] == 1 for pool in pools)


@contextmanager
def single_blas_thread() -> Iterator[None]:
    """Hold every loaded BLAS library at one thread, whatever OPENBLAS_NUM_THREADS the caller exported.

    The last bits of an SVD or an eigensolve follow the BLAS thread count (docs/runbooks/library-flags.md), and the
    record's bytes are those of the single-thread reduction order. A spawned pool worker keeps a caller's variable
    (parallel.py) and reads it when it imports numpy, so each pool item applies this bound itself. On darwin the
    bound covers nothing (blas_bound_holds), and its path differs from that of a record written with OpenBLAS, so
    --check applies the bounds of scripts/qet_chain_cross_path.py there and leaves the thread count unchecked.
    """
    with threadpool_limits(limits=1, user_api="blas"):
        pools = blas_pools()
        require(blas_bound_holds(pools, sys.platform), "every BLAS library runs on one thread")
        yield


# ---------------------------------------------------------------------------------------------------------------
# Pauli algebra on sparse strings


def string_product(left: PauliString, right: PauliString) -> tuple[int, PauliString]:
    """(i-power, string) of left * right; each string lists (site, letter) pairs in site order."""
    merged = dict(left)
    power = 0
    for site, letter in right:
        if site in merged:
            step, product = _PRODUCT[(merged[site], letter)]
            power += step
            if product == 0:
                del merged[site]
            else:
                merged[site] = product
        else:
            merged[site] = letter
    return power % 4, tuple(sorted(merged.items()))


def sum_product(left: PauliSum, right: PauliSum) -> PauliSum:
    out: PauliSum = {}
    for left_string, left_coef in left.items():
        for right_string, right_coef in right.items():
            power, string = string_product(left_string, right_string)
            out[string] = out.get(string, 0j) + left_coef * right_coef * _I_POWER[power]
    return {string: coef for string, coef in out.items() if abs(coef) > PRUNE}


def rotation(site: int, phi: float) -> tuple[PauliSum, PauliSum]:
    """U = exp(-i phi Y_site / 2) and its adjoint as Pauli sums."""
    cos, sin = math.cos(phi / 2), math.sin(phi / 2)
    string = ((site, Y_LETTER),)
    return {(): cos + 0j, string: -1j * sin}, {(): cos + 0j, string: 1j * sin}


def hamiltonian_terms(n: int, h: float, k: float) -> list[tuple[float, PauliString]]:
    """Terms of H without the constant: -h Z_j and 2k X_j X_{j+1}."""
    terms: list[tuple[float, PauliString]] = [(-h, ((j, Z_LETTER),)) for j in range(n)]
    terms += [(2 * k, ((j, X_LETTER), (j + 1, X_LETTER))) for j in range(n - 1)]
    return terms


# ---------------------------------------------------------------------------------------------------------------
# Majorana monomials and the Pfaffian


def _majorana_multiply(left: Monomial, right: Monomial, signed: bool) -> Monomial:
    """Product of sorted Majorana monomials: one factor -1 per pair (x in left, y in right) with x > y."""
    (p, a), (q, b) = left, right
    inversions = sum(len(a) - bisect_right(a, y) for y in b) if signed else 0
    return (p + q + 2 * inversions) % 4, tuple(sorted(set(a) ^ set(b)))


def majorana_multiply(left: Monomial, right: Monomial) -> Monomial:
    return _majorana_multiply(left, right, True)


def letter_monomial(site: int, letter: int) -> Monomial:
    """X_j, Y_j and Z_j as i-power and sorted Majorana indices (strings of Z to the left of site j included)."""
    if letter == Z_LETTER:
        return 3, (2 * site, 2 * site + 1)
    tail = 2 * site if letter == X_LETTER else 2 * site + 1
    return (3 * site) % 4, (*range(2 * site), tail)


def string_monomial(string: PauliString) -> Monomial:
    monomial: Monomial = (0, ())
    for site, letter in string:
        monomial = majorana_multiply(monomial, letter_monomial(site, letter))
    return monomial


def _pfaffian(matrix: np.ndarray, pivot_sign: bool) -> float:
    """Pfaffian of a real antisymmetric matrix by Parlett-Reid elimination with row-column pivoting."""
    a = np.array(matrix, dtype=float)
    size = a.shape[0]
    require(a.shape == (size, size) and size % 2 == 0, "the Pfaffian needs an even square matrix")
    value = 1.0
    for k in range(0, size - 1, 2):
        pivot = k + 1 + int(np.argmax(np.abs(a[k + 1 :, k])))
        if pivot != k + 1:
            a[[k + 1, pivot], k:] = a[[pivot, k + 1], k:]
            a[k:, [k + 1, pivot]] = a[k:, [pivot, k + 1]]
            if pivot_sign:
                value = -value
        if a[k + 1, k] == 0.0:
            return 0.0
        value *= a[k, k + 1]
        if k + 2 < size:
            tau = a[k, k + 2 :] / a[k, k + 1]
            a[k + 2 :, k + 2 :] += np.outer(tau, a[k + 2 :, k + 1]) - np.outer(a[k + 2 :, k + 1], tau)
    return value


def pfaffian(matrix: np.ndarray) -> float:
    return _pfaffian(matrix, True)


def pfaffian_expansion(matrix: Sequence[Sequence[float]]) -> float:
    """Pfaffian by first-row expansion; the exact definition for the small matrices of the controls."""
    size = len(matrix)
    if size == 0:
        return 1.0
    total = 0.0
    for j in range(1, size):
        keep = [i for i in range(size) if i not in (0, j)]
        minor = [[matrix[r][c] for c in keep] for r in keep]
        total += (-1) ** (j + 1) * matrix[0][j] * pfaffian_expansion(minor)
    return total


# ---------------------------------------------------------------------------------------------------------------
# Free-fermion ground state


class Chain:
    """Gaussian ground state of the open chain, with memoized Pauli-string expectations."""

    def __init__(self, n: int, h: float, k: float, gamma: np.ndarray, constant: float, flipped: bool) -> None:
        self.n, self.h, self.k = n, h, k
        self.gamma = gamma
        self.constant = constant
        self.flipped = flipped
        self.terms = hamiltonian_terms(n, h, k)
        self.by_site: list[list[int]] = [[] for _ in range(n)]
        for index, (_, string) in enumerate(self.terms):
            for site, _ in string:
                self.by_site[site].append(index)
        self._memo: dict[PauliString, float] = {}
        self._values: list[float] | None = None

    def expect(self, string: PauliString) -> float:
        cached = self._memo.get(string)
        if cached is not None:
            return cached
        power, indices = string_monomial(string)
        if len(indices) % 2:
            value = 0.0
        elif not indices:
            value = _I_POWER[power].real
        else:
            half = len(indices) // 2
            require((power + half) % 2 == 0, "a Hermitian Pauli string maps to a real Majorana expectation")
            sub = self.gamma[np.ix_(indices, indices)]
            value = (_I_POWER[(power + half) % 4] * pfaffian(sub)).real
        self._memo[string] = value
        return value

    def expect_sum(self, total: PauliSum) -> float:
        value = 0j
        for string, coef in total.items():
            value += coef * self.expect(string)
        require(abs(value.imag) < 1e-9, "a Hermitian Pauli sum has a real expectation")
        return value.real

    def term_values(self) -> list[float]:
        if self._values is None:
            self._values = [self.expect(string) for _, string in self.terms]
        return self._values

    def energy(self) -> float:
        return self.constant + sum(c * v for (c, _), v in zip(self.terms, self.term_values(), strict=True))

    def near_terms(self, a: int, b: int) -> list[int]:
        return sorted(set(self.by_site[a]) | set(self.by_site[b]))

    def far_sum(self, a: int, b: int) -> float:
        """Sum of coef * <T> over the terms that touch neither a nor b."""
        values = self.term_values()
        near = set(self.near_terms(a, b))
        return sum(c * values[i] for i, (c, _) in enumerate(self.terms) if i not in near)


def parity_string(n: int) -> PauliString:
    return tuple((j, Z_LETTER) for j in range(n))


def gamma_from_polar(polar: np.ndarray) -> np.ndarray:
    """Interleaved real antisymmetric covariance with Gamma[2j, 2l+1] = polar[j, l]."""
    n = polar.shape[0]
    gamma = np.zeros((2 * n, 2 * n))
    gamma[0::2, 1::2] = polar
    gamma[1::2, 0::2] = -polar.T
    return gamma


def svd_factors(matrix: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    u, singular, vt = np.linalg.svd(matrix)
    return u, singular, vt


def ground_chain(n: int, h: float, k: float, orient: bool = True) -> Chain:
    """Gaussian ground state of the open chain; a parity check corrects the orientation of an unresolved lowest mode.

    The orient flag exists for the planted fault of the orientation control; the records use the default.
    """
    require(n >= 2 and h > 0 and k >= 0, "the chain needs n >= 2, h > 0 and k >= 0")
    m = np.zeros((n, n))
    m[np.arange(n), np.arange(n)] = 2 * h
    m[np.arange(1, n), np.arange(n - 1)] = 4 * k
    u, singular, vt = svd_factors(m)
    polar = u @ vt
    constant = 0.5 * float(singular.sum())
    chain = Chain(n, h, k, gamma_from_polar(polar), constant, False)
    flipped = False
    if orient and chain.expect(parity_string(n)) < 0:
        flipped = True
        polar = polar - 2 * np.outer(u[:, -1], vt[-1, :])
        chain = Chain(n, h, k, gamma_from_polar(polar), constant, True)
    require(abs(chain.expect(parity_string(n)) - 1) < 1e-8, "the ground state has parity prod Z = +1")
    require(not flipped or singular[-1] < 1e-8 * singular[0], "a resolved lowest mode keeps its orientation")
    require(abs(chain.energy()) < 1e-9, f"the covariance puts the ground energy at zero (got {chain.energy():.3e})")
    return chain


def shifted(chain: Chain, shift: float) -> Chain:
    """The chain with its constant moved by shift: the planted fault of the energy-zero controls."""
    chain.constant += shift
    return chain


def inverted(chain: Chain) -> Chain:
    """The chain with Gamma negated, which is the highest-energy Gaussian state: a planted fault."""
    chain.gamma = -chain.gamma
    chain._memo.clear()
    chain._values = None
    return chain


# ---------------------------------------------------------------------------------------------------------------
# The protocol from Pauli sums


def near_value(chain: Chain, a: int, b: int, mu: int, phi: float) -> float:
    """Sum over the terms touching a or b of <g| P_mu U^dag T U P_mu |g> for outcome mu and Bob's angle phi."""
    projector: PauliSum = {(): 0.5 + 0j, ((a, X_LETTER),): 0.5 * mu + 0j}
    u, u_dagger = rotation(b, phi)
    total = 0.0
    for index in chain.near_terms(a, b):
        coef, string = chain.terms[index]
        rotated = sum_product(sum_product(u_dagger, {string: coef + 0j}), u)
        total += chain.expect_sum(sum_product(sum_product(projector, rotated), projector))
    return total


def protocol_energy(chain: Chain, a: int, b: int, phi_plus: float, phi_minus: float) -> float:
    """Mean energy after Alice's X_a measurement and Bob's rotations phi_mu on site b."""
    base = chain.far_sum(a, b) + chain.constant
    return base + near_value(chain, a, b, 1, phi_plus) + near_value(chain, a, b, -1, phi_minus)


def branch_sinusoid(chain: Chain, a: int, b: int, mu: int) -> tuple[float, float, float]:
    """(c, C, S) with near_value = c + C cos(phi) + S sin(phi), read from phi = 0, pi/2 and pi."""
    f0, f_half, f_pi = (near_value(chain, a, b, mu, phi) for phi in (0.0, math.pi / 2, math.pi))
    c = (f0 + f_pi) / 2
    return c, (f0 - f_pi) / 2, f_half - c


def stable_extraction(c_b: float, a_ab: float) -> float:
    return a_ab * a_ab / (math.hypot(c_b, a_ab) + c_b)


def pair_row(chain: Chain, a: int, b: int) -> dict[str, float]:
    """Optimal feedback of one ordered pair, evaluated generically, with its closed forms and controls."""
    h = chain.h
    injected = protocol_energy(chain, a, a, 0.0, 0.0)
    plus, minus = branch_sinusoid(chain, a, b, 1), branch_sinusoid(chain, a, b, -1)
    c_b = -(plus[1] + minus[1])
    a_ab = plus[2] - minus[2]
    phi_plus, phi_minus = math.atan2(-plus[2], -plus[1]), math.atan2(-minus[2], -minus[1])
    total = protocol_energy(chain, a, b, phi_plus, phi_minus)
    wrong = protocol_energy(chain, a, b, -phi_plus, -phi_minus) - injected
    probe = 0.7
    fit = plus[0] + plus[1] * math.cos(probe) + plus[2] * math.sin(probe)
    local = [chain.expect(string) * coef for coef, string in (chain.terms[i] for i in chain.near_terms(b, b))]
    c_closed = -sum(local)
    y_string = tuple(sorted(((a, Y_LETTER), (b, Y_LETTER))))
    yy = chain.expect(y_string)
    a_closed = h * yy
    e_closed = stable_extraction(c_closed, a_closed)
    scale = math.hypot(c_closed, a_closed)
    common = [injected - protocol_energy(chain, a, b, phi, phi) for phi in NO_COMMUNICATION_ANGLES]
    common_closed = [-(1 - math.cos(phi)) * c_closed for phi in NO_COMMUNICATION_ANGLES]
    return {
        "a": a,
        "b": b,
        "E_A": injected,
        "E_B": injected - total,
        "total_after": total,
        "C_b": c_b,
        "A_ab": a_ab,
        "phi_plus": phi_plus,
        "phi_minus": phi_minus,
        "E_A_closed": h * chain.expect(((a, Z_LETTER),)),
        "C_b_closed": c_closed,
        "A_ab_closed": a_closed,
        "E_B_closed": e_closed,
        "wrong_sign_rise": wrong,
        "wrong_sign_rise_closed": e_closed * (1 + 2 * c_closed / scale),
        "no_communication_max": max(common),
        "no_communication_deviation": max(abs(x - y) for x, y in zip(common, common_closed, strict=True)),
        "sinusoid_residual": abs(near_value(chain, a, b, 1, probe) - fit)
        + abs(plus[2] + minus[2])
        + abs(plus[1] - minus[1]),
        "YY": yy,
        "XX": chain.expect(tuple(sorted(((a, X_LETTER), (b, X_LETTER))))),
        "ZZ_connected": chain.expect(tuple(sorted(((a, Z_LETTER), (b, Z_LETTER)))))
        - chain.expect(((a, Z_LETTER),)) * chain.expect(((b, Z_LETTER),)),
    }


def pairs_item(task: tuple[int, float, float, int, tuple[int, ...]]) -> list[dict[str, float]]:
    """One pool item: the rows of Alice at site a against each listed Bob site.

    The Bob sites of one Alice share a ground state and its memoized Pfaffians. The outer ordered_map spreads the jobs;
    a map nested in a pool worker runs on the worker's single slot (parallel.py), so this loop stays inside the job.
    """
    n, h, k, a, bobs = task
    with single_blas_thread():
        chain = ground_chain(n, h, k)
        return [pair_row(chain, a, b) for b in bobs]


def curve_pairs(n: int, maximum: int) -> list[tuple[int, int, int]]:
    """(a, b, d) with a = n/2 - 1 - (d - 1)//2 and b = a + d, a window around the chain center."""
    return [(n // 2 - 1 - (d - 1) // 2, n // 2 - 1 - (d - 1) // 2 + d, d) for d in range(1, maximum + 1)]


# ---------------------------------------------------------------------------------------------------------------
# Dense exact diagonalization on state vectors


class Dense:
    """The chain Hamiltonian on 2^n amplitudes: diagonal plus bit-flip bonds, with the ground energy removed."""

    def __init__(self, n: int, h: float, k: float, shift: float) -> None:
        self.n, self.h, self.k = n, h, k
        index = np.arange(2**n)
        bits = (index[:, None] >> np.arange(n)) & 1
        self.diagonal = -h * (1 - 2 * bits).sum(axis=1).astype(float) + shift
        self.bonds = [index ^ (3 << j) for j in range(n - 1)]

    def energy(self, vector: np.ndarray) -> float:
        value = float(np.vdot(vector, self.diagonal * vector).real)
        for flipped in self.bonds:
            value += 2 * self.k * float(np.vdot(vector, vector[flipped]).real)
        return value


def apply_site(vector: np.ndarray, matrix: np.ndarray, site: int, n: int) -> np.ndarray:
    """Matrix on the qubit of bit 'site' of the amplitude index."""
    shaped = vector.reshape(2 ** (n - 1 - site), 2, 2**site)
    return np.einsum("ij,ajb->aib", matrix, shaped).reshape(-1)


def reference_matrix(n: int, h: float, k: float, constant: float) -> np.ndarray:
    """Dense H by Kronecker products, qubit j on bit j; the check of Dense.energy."""

    def embed(matrix: np.ndarray, site: int) -> np.ndarray:
        out = np.eye(1, dtype=complex)
        for j in reversed(range(n)):
            out = np.kron(out, matrix if j == site else np.eye(2))
        return out

    total = constant * np.eye(2**n, dtype=complex)
    for j in range(n):
        total += -h * embed(PAULI_MATRICES[Z_LETTER], j)
    for j in range(n - 1):
        total += 2 * k * embed(PAULI_MATRICES[X_LETTER], j) @ embed(PAULI_MATRICES[X_LETTER], j + 1)
    return total


def dense_ground(n: int, h: float, k: float, full: bool) -> tuple[float, np.ndarray, dict[str, float]]:
    """Lowest eigenpair of H without constant; the full space, or each parity sector of prod Z separately."""
    index = np.arange(2**n)
    bits = (index[:, None] >> np.arange(n)) & 1
    diagonal = -h * (1 - 2 * bits).sum(axis=1).astype(float)
    parity = bits.sum(axis=1) & 1
    info: dict[str, float] = {}
    if full:
        matrix = np.zeros((2**n, 2**n))
        matrix[index, index] = diagonal
        for j in range(n - 1):
            matrix[index, index ^ (3 << j)] += 2 * k
        values, vectors = eigh(matrix, subset_by_index=[0, 0], overwrite_a=True)
        return float(values[0]), vectors[:, 0].astype(float), info
    found: list[tuple[float, np.ndarray]] = []
    for sector in (0, 1):
        members = np.flatnonzero(parity == sector)
        position = np.full(2**n, -1)
        position[members] = np.arange(len(members))
        matrix = np.zeros((len(members), len(members)))
        matrix[np.arange(len(members)), np.arange(len(members))] = diagonal[members]
        for j in range(n - 1):
            matrix[np.arange(len(members)), position[members ^ (3 << j)]] += 2 * k
        values, vectors = eigh(matrix, subset_by_index=[0, 0], overwrite_a=True)
        info[f"sector_{sector}_energy"] = float(values[0])
        full_vector = np.zeros(2**n)
        full_vector[members] = vectors[:, 0]
        found.append((float(values[0]), full_vector))
    energy, vector = min(found, key=lambda item: item[0])
    return energy, vector, info


def rotation_matrix(phi: float) -> np.ndarray:
    return math.cos(phi / 2) * np.eye(2) - 1j * math.sin(phi / 2) * PAULI_MATRICES[Y_LETTER]


def minimize_angle(function: Callable[[float], float]) -> tuple[float, float]:
    """Global minimum of a smooth periodic function: a 24-point grid, then a bounded polish around the best point."""
    grid = [-math.pi + 2 * math.pi * i / 24 for i in range(24)]
    values = [function(x) for x in grid]
    best = grid[int(np.argmin(values))]
    result = minimize_scalar(
        function, bounds=(best - math.pi / 12, best + math.pi / 12), method="bounded", options={"xatol": 1e-13}
    )
    return (float(result.x), float(result.fun)) if result.fun < min(values) else (best, min(values))


def dense_pair(dense: Dense, psi: np.ndarray, a: int, b: int, angles: tuple[float, float]) -> dict[str, float]:
    """The protocol on state vectors: project, rotate, apply H; Bob's angle is also optimized numerically.

    The free-fermion angles enter the total-energy comparison alone; the wrong-sign rise is read at the negated
    angles of the dense optimum.
    """
    n = dense.n
    x_psi = apply_site(psi.astype(complex), PAULI_MATRICES[X_LETTER], a, n)
    branches = {mu: 0.5 * (psi + mu * x_psi) for mu in (1, -1)}

    def after(mu: int, phi: float) -> float:
        return dense.energy(apply_site(branches[mu], rotation_matrix(phi), b, n))

    injected = sum(dense.energy(branch) for branch in branches.values())
    at_ff = after(1, angles[0]) + after(-1, angles[1])

    def optimum_for(mu: int) -> tuple[float, float]:
        return minimize_angle(partial(after, mu))

    optimum = {mu: optimum_for(mu) for mu in (1, -1)}
    total_opt = sum(value for _, value in optimum.values())
    sin = {}
    for mu in (1, -1):
        f0, f_half, f_pi = after(mu, 0.0), after(mu, math.pi / 2), after(mu, math.pi)
        c = (f0 + f_pi) / 2
        sin[mu] = (f0 - f_pi) / 2, f_half - c
    wrong = after(1, -optimum[1][0]) + after(-1, -optimum[-1][0]) - injected
    common = [injected - (after(1, phi) + after(-1, phi)) for phi in NO_COMMUNICATION_ANGLES]
    return {
        "E_A": injected,
        "total_at_ff_angles": at_ff,
        "E_B_optimized": injected - total_opt,
        "total_optimized": total_opt,
        "C_b": -(sin[1][0] + sin[-1][0]),
        "A_ab": sin[1][1] - sin[-1][1],
        "phi_plus": optimum[1][0],
        "phi_minus": optimum[-1][0],
        "wrong_sign_rise": wrong,
        "no_communication_max": max(common),
        "probability_plus": float(np.vdot(branches[1], branches[1]).real),
    }


DenseTask = tuple[int, float, float, bool]
DenseJob = tuple[DenseTask, float, np.ndarray, int, int]
DENSE_DIFFERENCES = ("E_A", "total", "E_B", "C_b", "A_ab", "angle", "probability", "ff_closed_E_B", "ff_identity_A")


def dense_ground_item(task: DenseTask) -> tuple[float, np.ndarray, dict[str, float]]:
    """One pool item: the lowest eigenpair of one (n, k)."""
    n, h, k, full = task
    with single_blas_thread():
        return dense_ground(n, h, k, full)


def dense_pair_jobs(task: DenseTask, ground: float, psi: np.ndarray) -> list[DenseJob]:
    return [(task, ground, psi, a, b) for a in range(task[0]) for b in range(task[0]) if a != b]


def dense_pair_item(job: DenseJob) -> dict[str, float]:
    """One pool item: one ordered pair, its free-fermion row against the dense protocol on the solved ground state.

    The entries are the pair's terms of the maxima and minima that dense_reduce takes, so a term that does not apply
    is the neutral element of its reduction: 0 for the angle difference of a pair whose coefficient A vanishes, and
    infinity for the wrong-sign rise of a pair that extracts nothing.
    """
    (n, h, k, _), ground, psi, a, b = job
    with single_blas_thread():
        row = pair_row(ground_chain(n, h, k), a, b)
        ed = dense_pair(Dense(n, h, k, -ground), psi, a, b, (row["phi_plus"], row["phi_minus"]))
    angle = max(abs(row["phi_plus"] - ed["phi_plus"]), abs(row["phi_minus"] - ed["phi_minus"]))
    return {
        "E_A": abs(row["E_A"] - ed["E_A"]),
        "total": abs(row["total_after"] - ed["total_at_ff_angles"]),
        "E_B": abs(row["E_B"] - ed["E_B_optimized"]),
        "C_b": abs(row["C_b"] - ed["C_b"]),
        "A_ab": abs(row["A_ab"] - ed["A_ab"]),
        "angle": angle if abs(row["A_ab"]) > 1e-6 else 0.0,
        "probability": abs(ed["probability_plus"] - 0.5),
        "ff_closed_E_B": abs(row["E_B"] - row["E_B_closed"]),
        "ff_identity_A": abs(row["A_ab"] - row["A_ab_closed"]),
        "margin": ed["E_A"] - ed["E_B_optimized"],
        "rise": ed["wrong_sign_rise"] - ed["E_B_optimized"] if ed["E_B_optimized"] > 1e-8 else math.inf,
        "common": ed["no_communication_max"],
    }


def dense_reduce(
    task: DenseTask, ground: float, info: dict[str, float], parts: Sequence[dict[str, float]]
) -> dict[str, Any]:
    """The summary of one (n, k) from the terms of its ordered pairs."""
    n, h, k, full = task
    chain = ground_chain(n, h, k)
    worst = {key: max((part[key] for part in parts), default=0.0) for key in DENSE_DIFFERENCES}
    worst["constant"] = abs(chain.constant + ground)
    return {
        "n": n,
        "k": k,
        "method": "full space" if full else "parity sectors",
        "pairs": len(parts),
        "max_abs_difference": worst,
        "ground_state_flipped_orientation": chain.flipped,
        "dense_info": info,
        "dense_passivity_margin_min": min((part["margin"] for part in parts), default=math.inf),
        "dense_wrong_sign_rise_minus_E_B_min": min((part["rise"] for part in parts), default=math.inf),
        "dense_no_communication_max": max((part["common"] for part in parts), default=-math.inf),
    }


def dense_rows(tasks: Sequence[DenseTask]) -> list[dict[str, Any]]:
    """Free-fermion against dense diagonalization for every ordered pair of each (n, k), in two pooled stages.

    The eigensolves map first, one item per (n, k); the ordered pairs of all of them then map as one list, each item
    carrying the ground state its pair reads, and the summaries reduce the returned terms.
    """
    grounds = ordered_map(dense_ground_item, tasks, min_items=1)
    jobs = [
        job for task, (ground, psi, _) in zip(tasks, grounds, strict=True) for job in dense_pair_jobs(task, ground, psi)
    ]
    parts = ordered_map(dense_pair_item, jobs, min_items=1)
    rows = []
    cursor = 0
    for task, (ground, _, info) in zip(tasks, grounds, strict=True):
        count = task[0] * (task[0] - 1)
        rows.append(dense_reduce(task, ground, info, parts[cursor : cursor + count]))
        cursor += count
    return rows


def dense_item(task: DenseTask) -> dict[str, Any]:
    """One (n, k) through the same item functions in the calling process, for a bounded test."""
    ground, psi, info = dense_ground_item(task)
    return dense_reduce(task, ground, info, list(map(dense_pair_item, dense_pair_jobs(task, ground, psi))))


# ---------------------------------------------------------------------------------------------------------------
# Closed forms, fits and the record


def two_qubit_closed(h: float, k: float) -> tuple[float, float]:
    r = math.hypot(h, k)
    return h * h / r, math.hypot(h, 2 * k) - (h * h + 2 * k * k) / r


def two_qubit_rows() -> list[dict[str, Any]]:
    rows = []
    for k in TWO_QUBIT_COUPLINGS:
        e_a, e_b = two_qubit_closed(H_FIELD, k)
        chain = ground_chain(2, H_FIELD, k)
        pair = [pair_row(chain, 0, 1), pair_row(chain, 1, 0)]
        rows.append(
            {
                "k": k,
                "E_A_closed": e_a,
                "E_B_closed": e_b,
                "max_abs_difference_E_A": max(abs(r["E_A"] - e_a) for r in pair),
                "max_abs_difference_E_B": max(abs(r["E_B"] - e_b) for r in pair),
                "max_abs_difference_total": max(abs(r["total_after"] - (e_a - e_b)) for r in pair),
                "constant_minus_2r": abs(chain.constant - 2 * math.hypot(H_FIELD, k)),
            }
        )
    return rows


def product_state_row(n: int = 8) -> dict[str, Any]:
    chain = ground_chain(n, H_FIELD, 0.0)
    rows = [pair_row(chain, a, b) for a in range(n) for b in range(n) if a != b]
    return {
        "n": n,
        "max_abs_E_B": max(abs(r["E_B"]) for r in rows),
        "max_abs_difference_E_A_from_h": max(abs(r["E_A"] - H_FIELD) for r in rows),
    }


def fit_rows(
    rows: Sequence[dict[str, Any]], window: tuple[int, int], model: str, column: str = "E_B_closed"
) -> dict[str, Any]:
    """Least squares of ln(column) on [1, d, ln d] (model 'exponential') or [1, ln d] (model 'power').

    The default column is the closed form E_B = A^2 / (sqrt(C^2 + A^2) + C), which keeps its relative precision where
    the difference E_A - (energy after) is lost in rounding below about 1e-13.
    """
    points = [
        r for r in rows if window[0] <= r["d"] <= window[1] and abs(r["A_ab"]) >= NOISE_FLOOR and abs(r[column]) > 0
    ]
    require(len(points) >= 5, "the fit window keeps at least five points above the noise floor")
    d = np.array([float(r["d"]) for r in points])
    y = np.log(np.array([abs(r[column]) for r in points]))
    columns = [np.ones_like(d), -d, -np.log(d)] if model == "exponential" else [np.ones_like(d), -np.log(d)]
    design = np.stack(columns, axis=1)
    coefficients, *_ = np.linalg.lstsq(design, y, rcond=None)
    residual = float(np.sqrt(np.mean((design @ coefficients - y) ** 2)))
    out: dict[str, Any] = {
        "window": list(window),
        "points": len(points),
        "rms_residual": residual,
        "intercept": float(coefficients[0]),
    }
    if model == "exponential":
        out |= {"kappa": float(coefficients[1]), "power": float(coefficients[2])}
    else:
        out["exponent"] = float(coefficients[1])
    return out


def all_pairs_summary(rows: Sequence[dict[str, float]]) -> dict[str, Any]:
    """Maxima and minima over every ordered pair of one chain."""
    margin = min(rows, key=lambda r: r["E_A"] - r["E_B"])
    rise_rows = [r for r in rows if r["E_B"] > 1e-8]
    return {
        "pairs": len(rows),
        "passivity_margin_min": margin["E_A"] - margin["E_B"],
        "passivity_margin_min_pair": [int(margin["a"]), int(margin["b"])],
        "E_B_max": max(r["E_B"] for r in rows),
        "max_abs_E_B_minus_closed": max(abs(r["E_B"] - r["E_B_closed"]) for r in rows),
        "max_abs_A_minus_h_YY": max(abs(r["A_ab"] - r["A_ab_closed"]) for r in rows),
        "max_abs_C_minus_closed": max(abs(r["C_b"] - r["C_b_closed"]) for r in rows),
        "max_abs_E_A_minus_h_Z": max(abs(r["E_A"] - r["E_A_closed"]) for r in rows),
        "wrong_sign_rise_minus_E_B_min": min(r["wrong_sign_rise"] - r["E_B"] for r in rise_rows),
        "max_abs_wrong_sign_rise_minus_closed": max(
            abs(r["wrong_sign_rise"] - r["wrong_sign_rise_closed"]) for r in rows
        ),
        "no_communication_max": max(r["no_communication_max"] for r in rows),
        "max_abs_no_communication_minus_closed": max(r["no_communication_deviation"] for r in rows),
        "max_sinusoid_residual": max(r["sinusoid_residual"] for r in rows),
    }


def curve_table(rows_by_pair: dict[tuple[int, int], dict[str, float]], n: int) -> list[dict[str, Any]]:
    table = []
    for a, b, d in curve_pairs(n, CURVE_MAX_DISTANCE):
        r = rows_by_pair[(a, b)]
        keys = ("E_A", "E_B", "E_B_closed", "C_b", "A_ab", "YY", "XX", "ZZ_connected")
        table.append({"d": d, "a": a, "b": b} | {key: r[key] for key in keys})
    return table


def chain_tasks(
    n: int, k: float, pairs: Sequence[tuple[int, int]]
) -> list[tuple[int, float, float, int, tuple[int, ...]]]:
    grouped: dict[int, list[int]] = {}
    for a, b in pairs:
        grouped.setdefault(a, []).append(b)
    return [(n, H_FIELD, k, a, tuple(bobs)) for a, bobs in sorted(grouped.items())]


def coupling(g: float) -> float:
    return H_FIELD / (2 * g)


def within(value: float, band: tuple[float, float]) -> bool:
    return band[0] <= value <= band[1]


def validate_summary(label: str, summary: dict[str, Any]) -> None:
    """The control and identity checks that every table of pair rows must meet."""
    require(summary["passivity_margin_min"] > -CLOSED_FORM, f"{label}: passivity of every pair")
    require(summary["wrong_sign_rise_minus_E_B_min"] > 0, f"{label}: wrong-sign feedback raises the energy")
    require(summary["no_communication_max"] < CLOSED_FORM, f"{label}: no-communication extraction")
    require(summary["max_abs_A_minus_h_YY"] < IDENTITY_AT_LENGTH, f"{label}: A = h <Y Y>")
    require(summary["max_abs_E_B_minus_closed"] < IDENTITY_AT_LENGTH, f"{label}: E_B closed form")
    require(summary["max_abs_C_minus_closed"] < IDENTITY_AT_LENGTH, f"{label}: C_b closed form")
    require(summary["max_abs_E_A_minus_h_Z"] < IDENTITY_AT_LENGTH, f"{label}: E_A = h <Z>")
    require(summary["max_abs_wrong_sign_rise_minus_closed"] < IDENTITY_AT_LENGTH, f"{label}: wrong-sign closed form")
    require(
        summary["max_abs_no_communication_minus_closed"] < IDENTITY_AT_LENGTH, f"{label}: no-communication closed form"
    )
    require(
        summary["max_sinusoid_residual"] < IDENTITY_AT_LENGTH, f"{label}: branch energies are sinusoids in the angle"
    )


def validate(result: dict[str, Any]) -> None:
    """One require for every sentence of the README that states a checked fact; the file is written after this."""
    for row in result["two_qubit"]:
        require(
            max(row["max_abs_difference_E_A"], row["max_abs_difference_E_B"], row["max_abs_difference_total"])
            < CLOSED_FORM,
            f"N = 2 closed forms at k = {row['k']}",
        )
        require(row["constant_minus_2r"] < CLOSED_FORM, "the N = 2 constant is 2 r")
    require(
        result["product_state"]["max_abs_E_B"] < CLOSED_FORM
        and result["product_state"]["max_abs_difference_E_A_from_h"] < CLOSED_FORM,
        "k = 0: E_A = h and E_B = 0",
    )
    for row in result["dense_agreement"]:
        label = f"N = {row['n']}, k = {row['k']}"
        worst = row["max_abs_difference"]
        for key in ("E_A", "total", "E_B", "C_b", "A_ab", "constant", "probability"):
            require(worst[key] < AGREEMENT, f"{label}: free fermions against dense, {key}")
        for key in ("ff_closed_E_B", "ff_identity_A"):
            require(worst[key] < CLOSED_FORM, f"{label}: the closed form at small N, {key}")
        require(worst["angle"] < 1e-6, f"{label}: the optimal angles agree")
        require(row["dense_passivity_margin_min"] > -CLOSED_FORM, f"{label}: dense passivity")
        require(row["dense_wrong_sign_rise_minus_E_B_min"] > 0, f"{label}: dense wrong-sign feedback raises the energy")
        require(row["dense_no_communication_max"] < CLOSED_FORM, f"{label}: dense no-communication extraction")
        require(row["pairs"] == row["n"] * (row["n"] - 1), f"{label}: every ordered pair compared")
    for name, phase in result["phases"].items():
        require(
            phase["all_pairs"]["pairs"] == CHAIN_LENGTH * (CHAIN_LENGTH - 1),
            f"{name}: every ordered pair at N = {CHAIN_LENGTH}",
        )
        validate_summary(name, phase["all_pairs"])
    for entry in result["critical_scaling"]:
        label = f"critical, N = {entry['n']}"
        require(entry["summary"]["pairs"] == CURVE_MAX_DISTANCE, f"{label}: every distance of the curve")
        validate_summary(label, entry["summary"])
        require(
            cross_path.RATIO_BAND[0] < entry["exponent_ratio_E_B_over_YY"] < cross_path.RATIO_BAND[1],
            f"{label}: E_B follows A^2 / (2 C_b), twice the YY exponent",
        )


def scaling_entry(n: int, rows: Sequence[dict[str, float]]) -> dict[str, Any]:
    """The critical-point curve at one chain length with its three fits (E_B in two windows, |YY| in one)."""
    by_pair = {(int(r["a"]), int(r["b"])): r for r in rows}
    curve = curve_table(by_pair, n)
    magnitudes = [r | {"YY": abs(r["YY"])} for r in curve]
    return {
        "n": n,
        "summary": all_pairs_summary(rows),
        "curve": curve,
        "fit_E_B": fit_rows(curve, FIT_WINDOWS["critical"], "power"),
        "fit_E_B_long": fit_rows(curve, CRITICAL_LONG_WINDOW, "power"),
        "fit_YY": fit_rows(magnitudes, FIT_WINDOWS["critical"], "power", "YY"),
        "exponent_ratio_E_B_over_YY": fit_rows(curve, FIT_WINDOWS["critical"], "power")["exponent"]
        / fit_rows(magnitudes, FIT_WINDOWS["critical"], "power", "YY")["exponent"],
    }


def prediction_check(phases: dict[str, Any], scaling: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """The bands of prediction.md and prediction-addendum.md; a miss is reported, never raised."""
    para = phases["paramagnet"]["fit"]["kappa"]
    ordered = phases["ordered"]["fit"]["kappa"]
    critical = phases["critical"]["fit"]["exponent"]
    critical_y = phases["critical"]["fit_YY"]["exponent"]
    by_length = {entry["n"]: entry for entry in scaling}
    n96 = by_length[96]["fit_E_B"]["exponent"]
    n256 = by_length[256]
    sequence = [critical] + [by_length[n]["fit_E_B"]["exponent"] for n in CRITICAL_LENGTHS]
    ordered_curve = phases["ordered"]["curve"]
    plateau = [r["XX"] for r in ordered_curve if 6 <= r["d"] <= 28]
    magnitude = [abs(x) for x in plateau]
    fall = ordered_curve[3]["E_B_closed"] / ordered_curve[11]["E_B_closed"]
    m2 = 0.75**0.25
    return {
        "paramagnet_kappa": {
            "value": para,
            "predicted": 2 * math.log(2),
            "band": [1.18, 1.59],
            "within": within(para, (1.18, 1.59)),
        },
        "ordered_kappa": {
            "value": ordered,
            "predicted": 4 * math.log(2),
            "band": [2.36, 3.19],
            "within": within(ordered, (2.36, 3.19)),
        },
        "critical_E_B_exponent": {
            "value": critical,
            "predicted": 4.5,
            "band": [4.0, 5.0],
            "within": within(critical, (4.0, 5.0)),
        },
        "critical_YY_exponent": {
            "value": critical_y,
            "predicted": 2.25,
            "band": [2.0, 2.5],
            "within": within(critical_y, (2.0, 2.5)),
        },
        "critical_exponent_n96_minus_n64": {
            "value": n96 - critical,
            "band": [-0.2, 0.2],
            "within": within(n96 - critical, (-0.2, 0.2)),
        },
        "ordered_XX_plateau_signed": {
            "min": min(plateau),
            "max": max(plateau),
            "predicted": m2,
            "band_half_width": 0.02,
            "within": all(abs(x - m2) <= 0.02 for x in plateau),
        },
        "ordered_XX_plateau_magnitude": {
            "min": min(magnitude),
            "max": max(magnitude),
            "predicted": m2,
            "band_half_width": 0.02,
            "within": all(abs(x - m2) <= 0.02 for x in magnitude),
        },
        "ordered_E_B_fall_d4_to_d12": {"value": fall, "band_minimum": 1e3, "within": fall >= 1e3},
        "addendum_exponent_sequence": {
            "lengths": [CHAIN_LENGTH, *CRITICAL_LENGTHS],
            "values": sequence,
            "within": all(x < y for x, y in zip(sequence, sequence[1:], strict=False)),
        },
        "addendum_n256_exponent": {
            "value": n256["fit_E_B"]["exponent"],
            "band": [4.25, 4.60],
            "within": within(n256["fit_E_B"]["exponent"], (4.25, 4.60)),
        },
        "addendum_n256_long_window_exponent": {
            "value": n256["fit_E_B_long"]["exponent"],
            "band": [4.35, 4.65],
            "within": within(n256["fit_E_B_long"]["exponent"], (4.35, 4.65)),
        },
        "addendum_n256_YY_exponent": {
            "value": n256["fit_YY"]["exponent"],
            "band": [2.10, 2.35],
            "within": within(n256["fit_YY"]["exponent"], (2.10, 2.35)),
        },
    }


def build_result() -> dict[str, Any]:
    dense_tasks = [(n, H_FIELD, coupling(g), full) for n, full in DENSE_SIZES for _, g in PHASES]
    all_pairs = [(a, b) for a in range(CHAIN_LENGTH) for b in range(CHAIN_LENGTH) if a != b]
    chain_jobs = [(name, g, chain_tasks(CHAIN_LENGTH, coupling(g), all_pairs)) for name, g in PHASES]
    critical_jobs = [
        (n, chain_tasks(n, coupling(1.0), [(a, b) for a, b, _ in curve_pairs(n, CURVE_MAX_DISTANCE)]))
        for n in CRITICAL_LENGTHS
    ]
    tasks: list[Any] = []
    for _, _, jobs in chain_jobs:
        tasks += jobs
    for _, jobs in critical_jobs:
        tasks += jobs
    dense_summaries = dense_rows(dense_tasks)
    pair_rows = ordered_map(pairs_item, tasks, min_items=1)
    phases: dict[str, Any] = {}
    cursor = 0
    critical_rows: dict[int, list[dict[str, float]]] = {}
    for name, g, jobs in chain_jobs:
        rows = [r for part in pair_rows[cursor : cursor + len(jobs)] for r in part]
        cursor += len(jobs)
        by_pair = {(int(r["a"]), int(r["b"])): r for r in rows}
        curve = curve_table(by_pair, CHAIN_LENGTH)
        window = FIT_WINDOWS[name]
        phase: dict[str, Any] = {"g": g, "k": coupling(g), "all_pairs": all_pairs_summary(rows), "curve": curve}
        if name == "critical":
            phase["fit"] = fit_rows(curve, window, "power")
            phase["fit_YY"] = fit_rows([r | {"YY": abs(r["YY"])} for r in curve], window, "power", "YY")
            critical_rows[CHAIN_LENGTH] = [by_pair[(a, b)] for a, b, _ in curve_pairs(CHAIN_LENGTH, CURVE_MAX_DISTANCE)]
        else:
            phase["fit"] = fit_rows(curve, window, "exponential")
        phases[name] = phase
    for n, jobs in critical_jobs:
        critical_rows[n] = [r for part in pair_rows[cursor : cursor + len(jobs)] for r in part]
        cursor += len(jobs)
    scaling = [scaling_entry(n, critical_rows[n]) for n in (CHAIN_LENGTH, *CRITICAL_LENGTHS)]
    result: dict[str, Any] = {
        "schema": "qet-chain-reference/2",
        "model": {
            "h": H_FIELD,
            "n_long": CHAIN_LENGTH,
            "phases": {name: g for name, g in PHASES},
            "fit_windows": {name: list(window) for name, window in FIT_WINDOWS.items()},
            "critical_long_window": list(CRITICAL_LONG_WINDOW),
            "critical_lengths": list(CRITICAL_LENGTHS),
            "noise_floor": NOISE_FLOOR,
        },
        "two_qubit": two_qubit_rows(),
        "product_state": product_state_row(),
        "dense_agreement": dense_summaries,
        "phases": phases,
        "critical_scaling": scaling,
    }
    result["prediction_check"] = prediction_check(phases, scaling)
    validate(result)
    return result


def clean(value: Any) -> Any:
    """Plain Python values with floats cut to SIGNIFICANT_DIGITS digits, so the bytes survive a last-bit change."""
    if isinstance(value, dict):
        return {str(key): clean(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(item) for item in value]
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        number = float(value)
        if number == 0.0:
            return 0.0
        return float(f"{number:.{SIGNIFICANT_DIGITS - 1}e}")
    return value


def environment() -> dict[str, Any]:
    """Versions, the numeric path (numpy dispatch targets, each BLAS library with its core and thread count, the
    kernel caps) and the platform-dependent orientation flags. --check reads the path here, the caps aside, and compares
    the flags on the path that wrote them."""
    return {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "machine": platform.machine(),
        "numpy_dispatch": [name for name in __cpu_dispatch__ if __cpu_features__.get(name)],
        "blas": blas_pools(),
        "caps": {name: os.environ.get(name) for name in ("OPENBLAS_CORETYPE", "NPY_DISABLE_CPU_FEATURES")},
        "orientation_corrected_at_n64": {
            name: ground_chain(CHAIN_LENGTH, H_FIELD, coupling(g)).flipped for name, g in PHASES
        },
    }


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(clean(result), indent=1, sort_keys=True, allow_nan=False) + "\n"


def margin_at(n: int, k: float, pair: tuple[int, int]) -> float:
    """E_A - E_B of one ordered pair, computed on this path."""
    row = pair_row(ground_chain(n, H_FIELD, k), *pair)
    return row["E_A"] - row["E_B"]


def check_record(stored: dict[str, Any], result: dict[str, Any], here: dict[str, Any]) -> str:
    """Compare a stored record with its recomputation and say which rule applied; raise on a disagreement.

    One numeric path admits byte equality alone. Two paths admit the bounds of cross_path.compare, which leaves
    residual digits and one orientation flag uncompared, so its pass is reported with the count of each rule. The
    stored record passes validate first, which holds each residual to the threshold that build_result applied.
    """
    stored = dict(stored)
    written = stored.pop("environment", None)
    require(isinstance(written, dict), "the record names the environment it was written in")
    cross_path.check_environment(written, here)
    if cross_path.same_path(written, here):
        flags = "orientation_corrected_at_n64"
        require(written[flags] == here[flags], "the orientation flags differ on the numeric path that wrote them")
        require(
            serialize(result) == json.dumps(stored, indent=1, sort_keys=True, allow_nan=False) + "\n",
            "the record differs from its recomputation on the numeric path that wrote it",
        )
        return "record matches its recomputation byte for byte"
    validate(stored)
    counts = cross_path.compare(stored, json.loads(serialize(result)), margin_at)
    covered = ", ".join(f"{count} {name}" for name, count in counts.items())
    return f"record agrees with its recomputation on another numeric path within the field bounds: {covered}"


# ---------------------------------------------------------------------------------------------------------------
# Controls with mutants


@contextmanager
def patched(name: str, replacement: Any) -> Iterator[None]:
    """Replace a module-level function for the duration of one control."""
    original = globals()[name]
    globals()[name] = replacement
    try:
        yield
    finally:
        globals()[name] = original


def mutant_caught(check: Callable[[], bool]) -> bool:
    """A mutant is caught when its check raises ValueError or returns False."""
    try:
        return not check()
    except ValueError:
        return True


def antisymmetric(upper: Sequence[Sequence[int]]) -> np.ndarray:
    """Real antisymmetric matrix from the entries above the diagonal."""
    upper_array = np.array(upper, dtype=float)
    return np.triu(upper_array, 1) - np.triu(upper_array, 1).T


def check_pfaffian() -> bool:
    """The elimination agrees with the first-row expansion and squares to the determinant, with pivoting forced."""
    size6 = [[(i * 7 + j * 3) % 5 - 2 for j in range(6)] for i in range(6)]
    size8 = [[(i * 5 + j * 11) % 7 - 3 for j in range(8)] for i in range(8)]
    fixtures = [
        antisymmetric([[0, 1, -2, 3], [0, 0, 4, -5], [0, 0, 0, 6], [0, 0, 0, 0]]),
        antisymmetric(size6),
        antisymmetric(size8),
    ]
    for matrix in fixtures:
        expected = pfaffian_expansion(matrix.tolist())
        require(abs(expected) > 1e-6, "a fixture has a nonzero Pfaffian")
        if abs(pfaffian(matrix) - expected) > 1e-9 * max(1.0, abs(expected)):
            return False
        if abs(pfaffian(matrix) ** 2 - np.linalg.det(matrix)) > 1e-9 * max(1.0, abs(np.linalg.det(matrix))):
            return False
    return True


def check_majorana_map() -> bool:
    """Every Pauli string on three qubits equals its Majorana monomial as a matrix."""
    n = 3
    pauli = {0: np.eye(2, dtype=complex), **PAULI_MATRICES}

    def embed(factors: Sequence[np.ndarray]) -> np.ndarray:
        out = np.eye(1, dtype=complex)
        for factor in reversed(factors):
            out = np.kron(out, factor)
        return out

    majoranas = []
    for j in range(n):
        for letter in (X_LETTER, Y_LETTER):
            majoranas.append(embed([pauli[Z_LETTER]] * j + [pauli[letter]] + [pauli[0]] * (n - j - 1)))
    for combo in np.ndindex(*(4,) * n):
        string = tuple((site, int(letter)) for site, letter in enumerate(combo) if letter)
        matrix = embed([pauli[int(c)] for c in combo])
        power, indices = string_monomial(string)
        monomial = _I_POWER[power] * np.eye(2**n, dtype=complex)
        for index in indices:
            monomial = monomial @ majoranas[index]
        if not np.allclose(monomial, matrix):
            return False
    return True


def check_dense_operator(coupling_error: float = 1.0) -> bool:
    n, h, k = 4, 1.0, 0.4
    dense = Dense(n, h, k * coupling_error, 0.3)
    matrix = reference_matrix(n, h, k, 0.3)
    vector = np.array([math.sin(i + 1) + 1j * math.cos(2 * i) for i in range(2**n)])
    return abs(dense.energy(vector) - float(np.vdot(vector, matrix @ vector).real)) < 1e-12


def small_chain_agreement(coupling_scale: float = 1.0) -> bool:
    """Free fermions against dense diagonalization at n = 6 for the three phases, every ordered pair."""
    for _, g in PHASES:
        n, k = 6, coupling(g)
        ground, psi, _ = dense_ground(n, H_FIELD, k, True)
        dense = Dense(n, H_FIELD, k, -ground)
        chain = ground_chain(n, H_FIELD, k * coupling_scale)
        for a in range(n):
            for b in range(n):
                if a == b:
                    continue
                row = pair_row(chain, a, b)
                ed = dense_pair(dense, psi, a, b, (row["phi_plus"], row["phi_minus"]))
                gap = max(
                    abs(row["E_A"] - ed["E_A"]),
                    abs(row["E_B"] - ed["E_B_optimized"]),
                    abs(row["total_after"] - ed["total_at_ff_angles"]),
                )
                if gap > AGREEMENT:
                    return False
    return True


def check_coefficient_a(letter: int = Y_LETTER) -> bool:
    """The sine coefficient of the branch energies, A_ab, equals h <Y_a Y_b> and E_A equals h <Z_a>."""
    chain = ground_chain(8, H_FIELD, coupling(1.0))
    for a, b in ((2, 3), (2, 5), (6, 0)):
        row = pair_row(chain, a, b)
        string = tuple(sorted(((a, letter), (b, letter))))
        if abs(row["A_ab"] - H_FIELD * chain.expect(string)) > IDENTITY_AT_LENGTH:
            return False
        if abs(row["E_A"] - H_FIELD * chain.expect(((a, Z_LETTER),))) > IDENTITY_AT_LENGTH:
            return False
    return True


def check_coefficient_c(other_site: bool = False) -> bool:
    """The cosine coefficient of the branch energies, C_b, equals minus the mean of the terms that touch site b."""
    chain = ground_chain(8, H_FIELD, coupling(1.0))
    for a, b, elsewhere in ((3, 0, 5), (3, 7, 4), (4, 2, 6)):
        reference = pair_row(chain, a, elsewhere if other_site else b)["C_b_closed"]
        if abs(pair_row(chain, a, b)["C_b"] - reference) > IDENTITY_AT_LENGTH:
            return False
    return True


def check_orientation(orient: bool = True) -> bool:
    """A lowest mode below float resolution may come back with the wrong orientation; parity restores it."""

    def reversed_orientation(matrix: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """The SVD with the lowest mode forced to parity -1, from either orientation the library returns."""
        u, singular, vt = np.linalg.svd(matrix)
        n = matrix.shape[0]
        returned = Chain(n, H_FIELD, 0.0, gamma_from_polar(u @ vt), 0.0, False)
        if returned.expect(parity_string(n)) > 0:
            u[:, -1] = -u[:, -1]
        return u, singular, vt

    with patched("svd_factors", reversed_orientation):
        chain = ground_chain(CHAIN_LENGTH, H_FIELD, coupling(0.5), orient=orient)
    return chain.flipped and abs(chain.expect(parity_string(CHAIN_LENGTH)) - 1) < 1e-8 and abs(chain.energy()) < 1e-9


def check_closed_forms(shift: float = 0.0) -> bool:
    for k in TWO_QUBIT_COUPLINGS:
        e_a, e_b = two_qubit_closed(H_FIELD, k)
        row = pair_row(shifted(ground_chain(2, H_FIELD, k), shift), 0, 1)
        if max(abs(row["E_A"] - e_a), abs(row["E_B"] - e_b)) > CLOSED_FORM:
            return False
    return True


def check_passivity(shift: float = 0.0) -> bool:
    chain = shifted(ground_chain(8, H_FIELD, coupling(1.0)), shift)
    rows = [pair_row(chain, a, b) for a in range(8) for b in range(8) if a != b]
    return all(r["E_A"] - r["E_B"] > -CLOSED_FORM for r in rows)


def check_feedback_sign(sign: float) -> bool:
    """Bob's optimal angles, times sign, lower the energy below the injected value."""
    chain = ground_chain(8, H_FIELD, coupling(1.0))
    for a, b in ((2, 3), (2, 5), (5, 1)):
        row = pair_row(chain, a, b)
        after = protocol_energy(chain, a, b, sign * row["phi_plus"], sign * row["phi_minus"])
        if row["E_A"] - after <= 1e-6:
            return False
    return True


def check_no_communication(informed: bool) -> bool:
    """One angle for both outcomes never extracts; an angle that follows the outcome does."""
    chain = ground_chain(8, H_FIELD, coupling(1.0))
    a, b = 2, 4
    row = pair_row(chain, a, b)
    angles = [(row["phi_plus"], row["phi_minus"] if informed else row["phi_plus"])]
    angles += [(phi, phi) for phi in NO_COMMUNICATION_ANGLES]
    return all(row["E_A"] - protocol_energy(chain, a, b, plus, minus) <= CLOSED_FORM for plus, minus in angles)


def check_product_state(coupling_value: float) -> bool:
    chain = ground_chain(6, H_FIELD, coupling_value)
    return all(abs(pair_row(chain, a, b)["E_B"]) < CLOSED_FORM for a in range(6) for b in range(6) if a != b)


def check_ground_energy(inverse: bool) -> bool:
    chain = ground_chain(6, H_FIELD, coupling(2.0))
    return abs((inverted(chain) if inverse else chain).energy()) < 1e-9


def self_test() -> int:
    """Each control pairs a property that holds on the record's input with a mutant on which it fails."""
    controls = 0

    def control(name: str, baseline: Callable[[], bool], mutant: Callable[[], bool]) -> None:
        nonlocal controls
        require(baseline(), f"{name}: the property holds on the record's input")
        require(mutant_caught(mutant), f"{name}: the property fails on the mutant")
        controls += 1

    def pfaffian_without_pivot_sign(matrix: np.ndarray) -> float:
        return _pfaffian(matrix, False)

    def majorana_without_signs(left: Monomial, right: Monomial) -> Monomial:
        return _majorana_multiply(left, right, False)

    def pfaffian_mutant() -> bool:
        with patched("pfaffian", pfaffian_without_pivot_sign):
            return check_pfaffian()

    def majorana_mutant() -> bool:
        with patched("majorana_multiply", majorana_without_signs):
            return check_majorana_map()

    control("Pfaffian pivot sign", check_pfaffian, pfaffian_mutant)
    control("Majorana anticommutation signs", check_majorana_map, majorana_mutant)
    control("dense H against Kronecker products", check_dense_operator, lambda: check_dense_operator(1.1))
    control(
        "covariance of the ground state, not the top state",
        lambda: check_ground_energy(False),
        lambda: check_ground_energy(True),
    )
    control(
        "free fermions against dense diagonalization, n = 6", small_chain_agreement, lambda: small_chain_agreement(0.5)
    )
    control("A_ab and E_A against correlators", check_coefficient_a, lambda: check_coefficient_a(X_LETTER))
    control("C_b against the terms at site b", check_coefficient_c, lambda: check_coefficient_c(True))
    control("orientation of an unresolved lowest mode", check_orientation, lambda: check_orientation(False))
    control("N = 2 closed forms and the constant", check_closed_forms, lambda: check_closed_forms(shift=0.01))
    control("passivity of every pair", check_passivity, lambda: check_passivity(shift=-2.0))
    control("feedback sign lowers the energy", lambda: check_feedback_sign(1.0), lambda: check_feedback_sign(-1.0))
    control("no-communication extraction", lambda: check_no_communication(False), lambda: check_no_communication(True))
    control("product state extracts nothing", lambda: check_product_state(0.0), lambda: check_product_state(0.5))
    print(f"self-test passed: {controls} controls")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="write the record")
    mode.add_argument("--check", type=Path, help="recompute and compare with a written record")
    mode.add_argument("--self-test", action="store_true", help="run the paired controls")
    arguments = parser.parse_args()
    if arguments.self_test:
        return self_test()
    with single_blas_thread():
        result = build_result()
        here = environment()
        if arguments.out:
            result["environment"] = here
    result["sources"] = {Path(__file__).name: hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    if arguments.out:
        arguments.out.write_text(serialize(result), encoding="utf-8")
        print(f"wrote {arguments.out}")
        return 0
    stored = json.loads(arguments.check.read_text(encoding="utf-8"))
    with single_blas_thread():
        print(check_record(stored, result, here))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
