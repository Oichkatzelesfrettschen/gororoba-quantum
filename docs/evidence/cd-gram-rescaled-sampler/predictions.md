# Predictions: the Chebyshev-rescaled path sampler beside the monomial one

Written 2026-12-25 UTC, committed before the producer `scripts/cd_gram_rescaled_sampler.py` runs. The record compares the
Chebyshev-rescaled estimator, defined by the exploratory sampling-norm script of the Gram-moment follow-up (worker B, item 3),
with the monomial sampler of [the sampler-frontier record](../cd-gram-sampler-frontier/README.md) and
[the moment-scaling record](../cd-gram-moment-scaling/README.md), on their supports (identifiers, no new randomness).

## Estimator

With h = exact_floor / 2048 (half the exact lower end of lambda) and B = (A - h I) / h, tr T_k(A / m^2) / 2^n equals
sum_l gamma_l tr T_l(B) / 2^n, gamma_l the exact Chebyshev coefficients of t -> T_k((h / m^2)(t + 1)); the sum is
truncated at the least L from which every partial sum stays within 1/1000 of the exact moment. Each T_l(B) is a sum over
words in the letters of B: the identity with weight (m - h) / h and each defect letter L_p^T L_q (both orders) with weight
1 / h. The sampler draws l, then a degree i of T_l, then i letters, each with probability proportional to its absolute
weight; N = sum_l |gamma_l| sum_i |t_(l,i)| alpha^i with alpha = (|m - h| + 2 #pairs) / h; X = N s tr(W) / 2^n.

## Cells

The 38 cells of the sampler-frontier record (k = 8, 16 on every support, 32 on the supports of size 4n, all below x = n),
and k = 112 and 224 on the twelve supports at n = 5 to 7 of the moment-scaling record (above the frontier).

## Statement to prove

- R0 (proof, in the README). Every word is a product of signed permutation matrices, so |tr W| / 2^n <= 1, X^2 <= N^2 and
  S(eps) <= N^2 / eps^2 for this estimator as for the monomial one.

## Predictions

- R1. E[X^2] / N^2 <= 1 on every cell. Falsifier: one cell above 1.
- R2. ln N / x of the rescaled estimator lies below ln N_J / x of the monomial sampler on every cell with x >= 1.
  Falsifier: one such cell where it does not.
- R3. log2 S(1/100) of the rescaled estimator lies below that of the monomial sampler on every cell with x >= 1.
  Falsifier: one such cell where it does not.
- R4. The truncated rescaled sum reproduces the exact moment within 1/1000 on every cell (the truncation rule, computed).

## What the record does not decide

Estimators beyond these two (the centered and Pauli-grouped expansions of the worker script stay outside, and the record
says for each why); levels above 8; any lower bound on a classical algorithm.
