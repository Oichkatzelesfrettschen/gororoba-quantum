# Predictions: a second solver for lambda, exact sampler cost at small levels, and the truncation law on new families

Written 2026-12-24 UTC, committed before the ANU draw of the new supports and before the producer
`scripts/cd_gram_moment_scaling.py` runs. The record succeeds [the moment-levels record](../cd-gram-moment-levels/README.md)
and [the fixed-space record](../cd-gram-fixed-space/README.md) and imports their producers unchanged.

## Part 1: a second solver for lambda at n = 16 to 20

Inputs: the 60 supports at n = 16 to 20 of the moment-levels record, read through its `drawn_items` (identifiers of
that record, not new randomness). Second solver: a Lanczos iteration written apart from ARPACK, 120 steps with full
reorthogonalization, start vector cos(0.618 u + 0.3); its top Ritz value theta and residual r = |A v - theta v| / |v|.
Timing (exploratory, a support outside the record): 58 s at n = 20, residual 6e-9, agreement with ARPACK to 1e-8.

- P1a. theta lies inside the record's bracket [rayleigh_floor, lanczos_ceiling] / 1024 on all 60 supports.
  Falsifier: one support outside it.
- P1b. r <= 1e-6 on all 60, so an eigenvalue of A lies within 1e-6 of theta. Falsifier: one larger residual.
- P1c. The level means of theta / m at n = 16 to 20 exceed the saturating fit of the levels record (6.005 - 18.905 / n)
  at all five levels. Falsifier: one level at or below it.

## Part 2: the exact second moment of the path sampler at n = 5 to 7

Inputs: supports drawn from a fresh ANU draw by the moment-levels cursor: at each n = 5, 6, 7, two supports of size
2n and two of size 4n. Degrees k = 112, 224, 896 and the block route of the moment-levels producer; mu also by the
group route of the fixed-space producer.

- P2a. E[X^2] / (mu N_J^2 4^(-n)) >= 1 in every cell. Falsifier: one cell below 1.
- P2b. The same ratio is at most 1.5 at k = 224 and at most 1 + 1e-3 at k = 896 in every cell.
  Falsifier: one cell above.
- P2c. The block-route mu equals the group-route mu on every support. Falsifier: one disagreement.
- P2d. ln N_J / x >= 2.0 in every cell, x = k lambda / m^2. Falsifier: one cell below.

The record then states the sample count S(eps) = E[X^2] / eps^2 of the estimator for additive error eps, as
log2 S(1/100), and the level x*(n) = n ln 2 / c at which 2 ln N_J reaches 2 n ln 2, c the measured range of
ln N_J / x; that statement is derived from the cells, not predicted.

## Part 3: the truncation law on coefficient laws and greedy supports

Inputs at n = 7 and 8, size 2n, two supports per family and level, from the same fresh draw: law A, coefficients
uniform in {1, 2}; law B, uniform in {1, 2, 3, 4}; law C, uniform in {-3, -2, -1, 1, 2, 3} (a byte below 252 taken
modulo 6, larger bytes skipped); family G, unit coefficients on a support grown from one drawn index by adding at each
step the index that maximizes the largest eigenvalue of A (float, smallest index on ties). Quantity: J M^2 / (k lambda)
at k = 112 to 3584 of the moment-levels record, M the sum of |c_p|, lambda bracketed exactly, s0 = lambda / M^2.

- P3a. For laws A, B and C at k = 3584, J M^2 / (k lambda) lies below e and within 0.05 below rho*(s0) / s0 on every
  support. Falsifier: one support outside.
- P3b. For laws A, B and C at k = 3584 the ratio lies in [2.40, 2.72], the range of the drawn unit supports.
  Falsifier: one support outside.
- P3c. Every greedy support reaches s0 >= 1/2, where rho*(s0) has no root (exploratory: the root exists at
  s0 = 0.48 and the levels producer refuses it at 0.5), and J / k >= 0.9 at every k there. Falsifier: one greedy
  support with s0 < 1/2, or one cell with J / k < 0.9.

## What the record does not decide

A lower bound on any classical algorithm; the sampler at levels above 8; the truncation law at levels above 8.
