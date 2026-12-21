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

Findings: 7. Survives 1, fixed 3, refuted 1, boundary 1, and the repair read clean.
