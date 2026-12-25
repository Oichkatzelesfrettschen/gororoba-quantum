# Predictions: the path sampler below the frontier x = n

Written 2026-12-25 UTC, committed before the producer `scripts/cd_gram_sampler_frontier.py` runs and before any cell below
the frontier has been computed. The record succeeds [the moment-scaling record](../cd-gram-moment-scaling/README.md), whose
cells all lie above x = n, and reuses its supports and those of [the moment-levels record](../cd-gram-moment-levels/README.md)
as identifiers: the twelve supports at n = 5 to 7 of the moment-scaling record and the four supports at n = 8 of the
moment-levels record.

## Objects

The monomial path sampler of the moment-levels producer estimates tr T_k(A / m^2) / 2^n with normalization N_J, J the
truncation degree; each sample is X = N_J s tr(W) / 2^n with s a sign and W a word of signed-permutation letters, so
E[X^2] = N_J^2 sum_j pi_j q_j with q_j = E[(tr W / 2^n)^2] over words of length j and pi_j the weights of the expansion.
x = k lambda / m^2, mu the fixed-space dimension, and S(eps) = E[X^2] / eps^2 the sample count for additive error eps.

## Statement to prove

- Q0 (proof, written in the README). |tr W| / 2^n <= 1 for every word, so q_j <= 1 and E[X^2] <= N_J^2, and
  S(eps) <= N_J^2 / eps^2: the sampler is polynomial in n wherever ln N_J = O(ln n).

## Predictions

Degrees k = 8 and 16 on every support, and k = 32 on the supports of size 4n (every such cell has x below n).

- Q1. E[X^2] / N_J^2 <= 1 in every cell (the proved bound, computed). Falsifier: one cell above 1.
- Q2. E[X^2] / (mu N_J^2 4^(-n)) >= 1 in every cell. Falsifier: one cell below 1.
- Q3. Below the frontier the floor term is far from the second moment: E[X^2] / (mu N_J^2 4^(-n)) >= 10 in every cell at
  k = 8. Falsifier: one cell at k = 8 below 10.
- Q4. ln N_J / x stays within the range 2.0 to 6.0 measured above the frontier, in every cell with x >= 1.
  Falsifier: one such cell outside it.

The record then states S(1/100) per cell, between the floor bound mu N_J^2 4^(-n) / eps^2 and the proved bound
N_J^2 / eps^2, as derived quantities.

## What the record does not decide

A lower bound on any classical algorithm; estimators other than the monomial sampler (the Chebyshev-rescaled estimator
stays outside this record); levels above 8.
