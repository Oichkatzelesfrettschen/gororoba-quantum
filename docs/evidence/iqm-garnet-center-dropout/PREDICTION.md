# Prediction before the held-out test

Written on 2026-12-25 before the outcome distributions of the kernel circuits were compared with any fitted model.

## Models

All three are fitted to the 64 coupler and star circuits of the jobs `check-a` and `check-b` alone.

- **couplers**: loss per CZ, dephasing per CZ, and T1 and T2 of the three leaves (18 parameters).
- **center pulses**: the same with a loss per quarter turn of the center QB8 (19).
- **center dropout**: the same with a share of shots in which QB8 has left the qubit levels before the first CZ: it
  reads 1, and a CZ with it leaves its neighbor dephased (20).

The contrast of the kernel circuits was read for these models and others during the search and is no test of them.

## Test

The 80 framed kernel circuits of both jobs, each with its full outcome distribution, scored by the Pearson sum of the
three models at their fitted parameters.

## Prediction

The sum falls in the order couplers, center pulses, center dropout, for each operand in each job (four cells).

## What counts against it

The center dropout model is refused as an account of the kernel circuits if its sum is not the lowest in all four
cells. A bootstrap over circuits gives the error of each difference; a difference below two errors counts as no order.
No model is expected to reach a sum near the degrees of freedom, since the coupler circuits themselves scatter by 0.035
in the reading of QB8 beyond a counting error of 0.007.
