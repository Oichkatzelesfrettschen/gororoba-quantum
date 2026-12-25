# Predictions addendum: the Pauli-grouped Chebyshev sampler

Written 2026-12-25 UTC after the first output and its first reader, committed before the producer computes any second
moment of this estimator. [predictions.md](predictions.md) stays unchanged.

## What was seen before this file

The first reader of the record computed, for each of the 16 supports, the weight alpha_P of the Pauli-grouped expansion of
the exploratory script (worker B, item 3) against the record's alpha, and found alpha_P < alpha on the two supports of size
20 at n = 5 and the two of size 24 at n = 6, an exact tie on one support of size 10 at n = 5, and alpha_P > alpha on the
rest; it also compared the proved bound N_P^2 / eps^2 with the record's exact sample count on those cells. No second moment
of the Pauli-grouped sampler has been computed.

## Estimator

The same h, B, gamma_l and truncation L as the rescaled estimator. A is written as m I plus, for each shift z, the diagonal
d_z(u) (the sum of the defect vectors of the pairs with p xor q = z) times the translation by z; each d_z is expanded in Walsh
characters, so B is a weighted sum of the identity (weight (m - h) / h) and Pauli strings X^z Z^chi (weight
|Walsh(d_z)(chi)| / (2^n h)). The sampler draws words of these letters by absolute weight; N_P uses
alpha_P = (|m - h| + sum |Walsh| / 2^n) / h.

## Predictions

- R5. Every Pauli string is a signed permutation matrix, so X^2 <= N_P^2 (proof in the README), and E[X^2] / N_P^2 <= 1 on
  every cell. Falsifier: one cell above 1.
- R6. The Pauli-grouped sampler has the lower log2 S(1/100) of the two on every cell of the four supports with
  alpha_P < alpha, and the rescaled sampler on every cell of the other supports, the tie included. Falsifier: one cell
  where the other estimator is lower.

The record then names, per cell, the lower of the two as the best estimator it retains. The centered and Pauli-grouped
monomial expansions stay outside: their exploratory rates lie above both Chebyshev variants at every size of the
exploratory table (m = 14, 56, 112), a reason that rests on exploratory float values.
