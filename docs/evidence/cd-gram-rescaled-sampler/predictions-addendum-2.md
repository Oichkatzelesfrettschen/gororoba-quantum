# Predictions addendum 2: the centered and Pauli-grouped monomial samplers

Written 2026-12-25 UTC after the record of [predictions-addendum.md](predictions-addendum.md) and its two readers, committed
before the producer computes any second moment of these samplers. The earlier prediction files stay unchanged.

## What was seen before this file

The exploratory script (worker B, item 3) gives float values of ln N for three more expansions at m = 14, 56 and 112 and
k = 112 to 3584: the centered expansion in powers of A - m I over the defect letters (lnN_c), the monomial expansion in powers
of A over the identity and the Pauli strings (lnN_PJ), and the centered expansion over the Pauli strings of A - m I (lnN_Pc).
Their means at m = 14 and k = 3584 lie above both Chebyshev samplers. The record holds no value of these samplers on its
62 cells, and no second moment of them exists.

## Route

All five defect-letter and Pauli samplers share their words' second moments through one identity: with T_j the sum over the
blocks d of tr S_d^j, S_d the block of the defect letters, the weighted block of identity weight c and letter weight w has
sum_d tr (c I + w S_d)^i = sum_j C(i, j) c^(i - j) w^j T_j, and the Pauli blocks have eigenvalues c + w V with V a
two-dimensional Walsh transform of the absolute Walsh table. The monomial sampler's sample count, recomputed this way, is a
control: it must equal the value the sampler-frontier and moment-scaling records hold.

## Predictions

- R7. The monomial sample count recomputed by the shift identity equals the cited records' value within 2 micro-bits on every
  cell. Falsifier: one cell outside.
- R8. On every cell, the lower of the two Chebyshev samplers has a lower log2 S(1/100) than each of the centered, the
  Pauli-grouped monomial and the Pauli-grouped centered samplers, each truncated by the same 1/1000 rule. Falsifier: one cell
  where one of them is lower.
