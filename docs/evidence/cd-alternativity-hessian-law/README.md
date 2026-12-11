# The tangent Hessian law of the alternativity maximizers at d = 128 and 256

[scripts/cd_alternativity_hessian_law.py](../../../scripts/cd_alternativity_hessian_law.py) writes [record.json](record.json) and
extends [cd-alternativity-moment-max](../cd-alternativity-moment-max/README.md), whose record stops at d = 64 and keeps its
bytes. [PREDICTIONS.md](PREDICTIONS.md) holds the law, the controls and the falsifiers, written before the first run.
Notation follows the neighbor: A_n has dimension d = 2^n under `cd_core.cd_sign`, R(a) = tr M_a^2 / |a|^4, and the
zero-divisor value is R = 8 + (4^(n-1) - 16)/3 (BCDI Theorem 8.2, arXiv 0905.2987): 1368 at d = 128 and 5464 at d = 256.

## Result

The lowest eigenvalue of the tangent Hessian at an L-BFGS end point whose value reaches the bound equals -4 (R - 8) at d = 128 and d = 256, the
fourth and fifth level after the three of the neighbor (-64, -320, -1344 at d = 16, 32, 64). Every prediction holds
(`verdicts` in the record).

| d | bound | Gaussian starts at the bound | predicted lowest | largest deviation | tangent nullity | largest top eigenvalue |
|---|---|---|---|---|---|---|
| 128 | 1368 | 64/64 | -5440 | 2.4e-11 | 11 at 64 of 64 | 9.4e-6 |
| 256 | 5464 | 16/16 | -21824 | 7.3e-11 | 11 at 16 of 16 | 3.0e-5 |

- The nullity counts tangent eigenvalues within 1e-6 times the bound of zero. The count 11 is the dimension of the
  Stiefel family V_2(R^7) of the unit sedenion zero divisors, as at d = 16 to 64; that reading is a hypothesis: the
  count is a numerical Hessian nullity at the end points, and the record stores neither the optimizer's termination
  status nor the tangent gradient norm of the end points, only the end value (within 1e-6 of the bound) and the
  Hessian spectrum.
- The largest excess of an end value over the bound is 9.1e-13 at d = 128 and 3.6e-12 at d = 256.
- Scope: floating-point L-BFGS from 80 Gaussian starts, one producer. The law is a measured pattern on five levels, and
  its proof is open. The values at d >= 128 come from the end points L-BFGS reached, so the record says nothing about
  a maximizer that the search did not reach or about membership of those end points in a family.

## Doubling lifts (exploratory, untested as a claim)

For three maximizers a at each of d = 16, 32 and 64, the record applies two maps from level d to level 2d and keeps
R(q) / R(a) and the norm of the tangent gradient at q:

| lift | R(q) / R(a) | tangent gradient norm |
|---|---|---|
| ((a, 0) + e_d (a, 0)) / sqrt 2 | 2 at all 9 maximizers | at most 1.1e-5 |
| (a, e_1 a) / sqrt 2 | 1.68 to 2.29 | 39.2 to 581.7 |

- The first lift gives R(q) = 2 R(a), a near-critical point, and the second gives non-critical points, so neither
  reaches the zero-divisor value 4 R - 8 at the next level.
- Neither lift starts from a saddle below the bound, so the record leaves untested the doubling lead that a lifted
  saddle at level d lands on a saddle of value 4 R - 8. The map of that lead is not defined in this tree.
- The numeric observations vary with the maximizer inside its family, so the replay compares the counts
  (`e_d_doubles_R`, `e_d_critical`, `e_1_critical`) exactly and compares only the shape of the `observed` values. The
  scratch predictions of R(q) = 4 R - 8 for both maps failed (PREDICTIONS.md).

## Replay

`"$PYTHON" -B -W error scripts/cd_alternativity_hessian_law.py --check docs/evidence/cd-alternativity-hessian-law/record.json`
(gate `core-cd-alternativity-hessian-law`) recomputes the whole record from the seed (about 12 seconds on two CPUs). The
seed is its own QRNG value (draw 2026-11-28T081947Z, index 300). The values that wander at the 1e-11 level or inside the
maximizer family (the excess over the bound, the deviation from the law, the top tangent eigenvalue, the lift
observations) enter the record as flags (`excess_within_cap`, `law_within_tol`, `top_within_tol`) that the replay
compares exactly, with the numbers under `observed` compared by shape only; the extreme eigenvalues, the counts and the
nullity are compared within 1e-6 of max(1, abs(value)) or exactly. The record names its platform (CPU model, numpy
dispatch targets, OpenBLAS core; shape-compared): an AMD Ryzen 5 5600X3D, numpy 2.5.4, X86_V3, OpenBLAS core Haswell.
`--self-test` checks the law formula, the controls at d = 16, 32 and 64 (lowest eigenvalue and nullity 11), an unpolished
start, mutated verdict flags, an empty record, and a comparator that must accept changed observations and reject a
flipped flag, a nulled observation, a missing observation key and a drifted prediction.
