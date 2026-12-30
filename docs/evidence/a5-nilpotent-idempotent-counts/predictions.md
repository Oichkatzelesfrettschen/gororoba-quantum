# Predictions for the parameter, generic-table and two-term sections

Recorded 2026-12-19 UTC before the first `--out` run of `scripts/a5_nilpotent_idempotent_counts.py` with schema 2.
Items marked "replay" repeat an exploratory computation already seen; the others are new.

| Id | Input | Prediction | Counts against |
|---|---|---|---|
| Q1 | doubling with all parameters -1, levels 1 to 5 | equals `cd_core.cd_sign` on every basis pair | any mismatch |
| Q2 | the 15 parameter rows (n = 2 at q = 3, 5, 7; n = 3 at q = 3, 5) | identity failures 0; square-zero and idempotent counts equal the parameter -1 formulas (replay at n = 2) | any count off its formula |
| Q3 | n = 1, q = 3, parameter 1 | 2 idempotents other than 0 and 1, against 0 at parameter -1 | equal counts |
| Q4 | every case and parameter row | idempotents + (square-zero - 1)/(q - 1) = (q^k - 1)(q^(k-1) + 1)/(q - 1), k = 2^(n-1) | any row off it |
| Q5 | 4 seeded generic antisymmetric tables at n = 2 (q = 3) and n = 3 (q = 3, 5) | identity failures 0 and the same counts as the cd_core table; every n = 3 table fails associativity on some basis triple | any identity failure or count change |
| Q6 | s(1, 2) negated, A_2 over F_3 | 10 of 64 basis triples fail associativity (an external reviewer's count) | another count |
| Q7 | two-term elements e_i +- e_j, D = 16 and 32 | Gram spectrum in {0, 2, 4} with equal multiplicities of 0 and 4; kernel dimension independent of the relative sign; rank over F_p equals rank over Q at p = 3, 5, 7, 11 (replay at D = 16) | any failure |
| Q8 | the same elements modulo 2 | rank D / 2 for every element (replay at D = 16) | any other rank |
| Q9 | D = 16 kernel dimensions | 126 elements with kernel 0 and 84 with kernel 4 (replay) | another histogram |

No number is predicted for the D = 32 kernel histogram; it is exploratory.

## Addendum after the agy review of d4cb9da60

The generic-table seed 20261219 was a date literal, which the repository's seed rule forbids. It is replaced by 23436,
index 0 of the ANU QRNG draw `docs/evidence/anu_qrng/draw-2026-12-19T195420Z.json`, which redraws all twelve
generic tables. Recorded before the rerun:

| Id | Input | Prediction | Counts against |
|---|---|---|---|
| Q5' | the 12 generic tables at seed 23436 | identity failures 0 and the cd_core counts at every table; every n = 3 table fails associativity on some basis triple; associator counts not predicted | any identity failure or count change, or an associative n = 3 table |
| Q10 | every other row of the record | byte-identical to the run at d4cb9da60 | any other change in `result.json` |

## Addendum after the second review pass on fe4fada65

Three readers found that "every nonzero parameter vector" admits a vector with a zero entry, where the norm is
degenerate, and two of them give different counts there. Two controls at n = 2 over F_3 decide it. Recorded
2026-12-22 UTC before the rerun:

| Id | Input | Prediction | Counts against |
|---|---|---|---|
| Q11 | parameters (1, 0) and (0, 1), n = 2, F_3 | norm forms <1, -1, 0, 0> and <1, 0, -1, 0>; identity failures 0 and predicate mismatches 0; 9 square-zero elements, 18 idempotents other than 0 and 1 against the formula's 12, so 22 isotropic-line terms against 16 | 6 idempotents or 1 square-zero element at (0, 1), one reader's hand count, or any other number |
| Q12 | every other row of the record | identical to the record at fe4fada65 | any other change in `result.json` |
