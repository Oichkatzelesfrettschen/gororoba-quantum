# Reconciliation: PR 1326

## Prediction

Board entry before any run:

- Inputs: every vector of F_3^4, F_3^8, F_5^2, F_5^4 and F_7^2.
- Predicted: the fold equals the exact rank mod p on every vector.
- Predicted null-cone counts, zero included: 33, 2241, 9, 145 and 1.
- Predicted: the mutant disagrees.

Result: the hosted `tests` check passes on d9756181c, so the prediction holds. Both readers re-derived the counts by hand, agy by the quadric formula and Savant by counting coordinates.

## Findings

| # | Finding | Readers | Disposition |
|---|---|---|---|
| 1 | All six brief claims hold (convention: cd_core norm is sum(x_i^2) with trivial scalar star) | agy, Savant | survives as confirmation |
| 2 | The third assertion is wrong at dimension 1, and dimension 1 is untested | agy, Savant | fixed in 6f372003b: (3,1,1) and (5,1,1) join the fields, and each nonzero vector is checked against its own norm |
| 3 | The docstring cites the Lean paths without sha256 and commit | agy | refuted as a defect: the module's existing citation follows the same form, and the PR body carries the sha256 and the fully gated commit 59b098c8a |
| 4 | The refusal test misses moduli 0, bool and float, and float coordinates | agy | fixed in 6f372003b |
| 5 | `int(entry)` would truncate a non-integral Fraction | Savant | fixed in 6f372003b: a non-integral entry raises, and numerators are read |
| 6 | `isinstance(..., int)` admits int subclasses, where cd_core uses `type(...) is int` for the dimension | Savant | boundary: the coordinate checks of cd_core and the rational fold use isinstance, and no rule asks for more |
| 7 | Repair read of 6f372003b | agy | no defect |
| 8 | Trial division in `_odd_prime` costs about 10^9 divisions at a 61-bit prime, while cd_kernel accepts any u64 prime | Advisor | fixed: deterministic Miller-Rabin over the twelve prime bases up to 37 (Sorenson and Webster, Math. Comp. 86 (2017), doi 10.1090/mcom/3134), moduli below 2**64 as in cd_kernel; 561, 3215031751 (a strong pseudoprime to 2, 3, 5, 7) and 2**32 + 1 refused, 2**61 - 1 and 2**64 - 59 accepted |

Findings: 8. Survives 1, fixed 4, refuted 1, boundary 1, and the repair read clean. The Advisor read last.
