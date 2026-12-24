"""Closed-form invariants of the sign table of the 2^n-dimensional Cayley-Dickson algebra.

`cd_core.cd_sign` is the specification. Status of each law, by evidence class:
- Row sums 2 - D (k = 0) and +2 (k != 0): proved for every n by the anticommutation of distinct imaginary units.
- Associator mean (28 D - 48) / D^3 = (7 * 2^(n-2) - 3) / 2^(3n-4): proved for every n >= 2 (gororoba-quantum A5-649,
  docs/notes/topics/cd_associator_defect_census.md; gororoba-math `Tower.card_assocPhase_true`).
- Bentness |W2(S_n)| = 2^n: computed exhaustively to n = 7 by the tests; proved for every n by gororoba-math
  `Tower.signWalsh_sq` (lean/GororobaMath/CayleyDickson/SignBent.lean, sha256
  4227ae9d3cf27aea055b07c1b85665bec05663d6a98fc29b9ce305039ca524d7, commit 1865b8848).
- Cariow multiplication count (D^2 - D + 4) / 2: the row-twist count; a schedule attaining it is built only at D = 16.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from cd_core import cd_sign


@dataclass(frozen=True)
class CDAlgebraProfile:
    """Exact rational structural invariants of the 2^bits Cayley-Dickson algebra."""

    bits: int
    dim: int
    linear_twist_mismatches: int
    cariow_row_twist_mismatches: int
    cariow_multiplications: int
    associator_mean: Fraction
    associator_fraction: Fraction
    return_probability: Fraction
    uniform_floor: Fraction
    visibility_ratio: Fraction


def cd_sign_bent_and_associator_profile(bits: int) -> CDAlgebraProfile:
    """Return exact closed-form Cayley-Dickson invariants at dimension 2**bits (bits >= 2).

    - Bentness of `S_n[k, p] = s(p, k ^ p)` puts the Hamming distance of S_n to every affine sign mask at
      (D^2 -+ D) / 2, so the minimum over linear twists is `D * (D - 1) // 2`.
    - Row sums `(2 - D)` for `k = 0` and `+2` for `k != 0` fix the optimal row-only twist
      (Cariow schedule) at `(D^2 - 3D + 4) // 2` mismatches and `(D^2 - D + 4) // 2`
      general multiplications.
    - The mean basis associator sign is `(7 * 2^(n-2) - 3) / 2^(3n-4)`, whose square is
      the exact all-zero return probability of `coherent_cd_sign.associator_return(bits)`.
    """
    if type(bits) is not int or bits < 2:
        raise ValueError("bits must be an integer >= 2")
    dim = 1 << bits
    linear_mismatches = (dim * (dim - 1)) // 2
    cariow_mismatches = (dim * dim - 3 * dim + 4) // 2
    cariow_muls = dim + cariow_mismatches
    assoc_mean = Fraction(7 * (1 << (bits - 2)) - 3, 1 << (3 * bits - 4))
    assoc_frac = (assoc_mean + 1) / 2
    ret_prob = assoc_mean * assoc_mean
    uniform_floor = Fraction(1, 1 << (3 * bits))
    return CDAlgebraProfile(
        bits=bits,
        dim=dim,
        linear_twist_mismatches=linear_mismatches,
        cariow_row_twist_mismatches=cariow_mismatches,
        cariow_multiplications=cariow_muls,
        associator_mean=assoc_mean,
        associator_fraction=assoc_frac,
        return_probability=ret_prob,
        uniform_floor=uniform_floor,
        visibility_ratio=ret_prob / uniform_floor,  # return probability over the uniform 2^(-3n)
    )


def cd_sign_table_2d_walsh_spectrum(bits: int) -> tuple[np.ndarray, int]:
    """Compute the 2D Walsh-Hadamard transform and row-sum L1 norm of S_n[k, p] = s(p, k^p)."""
    if type(bits) is not int or not (1 <= bits <= 8):
        raise ValueError("bits must be an integer in 1..8 for dense 2D spectrum verification")
    dim = 1 << bits
    table = np.empty((dim, dim), dtype=np.float64)
    for k in range(dim):
        for p in range(dim):
            table[k, p] = float(cd_sign(dim, p, k ^ p))
    row_l1 = int(round(float(np.sum(np.abs(np.sum(table, axis=1))))))
    hadamard = np.ones((1, 1))
    for _ in range(bits):
        hadamard = np.block([[hadamard, hadamard], [hadamard, -hadamard]])
    return hadamard @ table @ hadamard, row_l1
