# Gram-sampler moment scaling: a second solver for lambda, the exact sampler cost at small levels, and the truncation law on new families

`result.json` is the output of [`scripts/cd_gram_moment_scaling.py`](../../../scripts/cd_gram_moment_scaling.py) `--out`;
`--check` recomputes it and compares bytes, and `--self-test` runs the controls of its detectors.
[predictions.md](predictions.md) states P1 to P3 with their falsifiers and entered git in commit 4962323f8, before the ANU
draw `draw-2026-12-25T001114Z` (commit eba429c42) supplied the new supports and before the producer ran. The record succeeds
[the moment-levels record](../cd-gram-moment-levels/README.md) and [the fixed-space record](../cd-gram-fixed-space/README.md)
and imports their producers unchanged. The review record is
[docs/archive/reviews/cd-gram-moment-scaling/record.md](../../archive/reviews/cd-gram-moment-scaling/record.md).

## Why the record exists

The moment-levels record brackets the largest eigenvalue lambda of A = L_x^T L_x at n = 16 to 20 between an exact Rayleigh
lower end and an ARPACK Lanczos estimate of the upper end, with no second solver at those levels. Its path sampler has a second
moment computed exactly only at n = 8, and its truncation law J of about 2.7 k lambda / m^2 was measured on drawn unit
supports alone. This record adds a second solver, the exact second moment at n = 5 to 7 with the sample count it implies, and
the truncation law on three coefficient laws and on supports grown greedily for the largest eigenvalue.

**Evidence class.** Exact: characteristic polynomials, power sums, truncation degrees, the lambda brackets of statements 2
and 3 (from characteristic polynomials), second moments and fixed dimensions. Numerical: the n = 16 to 20 brackets of
statement 1, imported from the moment-levels record, whose lower end is an exact Rayleigh quotient and whose upper end is a
rounded ARPACK estimate, not a certified bound; the second solver's agreement with them is agreement between two numerical
solvers, and its residual certifies an eigenvalue of A within 5e-7 of theta, not that no larger eigenvalue exists. Float, rounded before it is written: the Lanczos Ritz values (units of 1e-3 grid steps, with a guard of
1e-3 against a rounding boundary), the residual class (below 5e-7, near, above 2e-6), logarithms (units of 1e-6) and the
greedy eigenvalue search. The record reproduces its bytes under two OpenBLAS core types (Haswell and SandyBridge). The
sample-count reading of statement 2 is inference from the measured cells. Three verdicts read x, s0 and rho*(s0) at the
midpoint of the exact lambda bracket, a step the predictions leave unstated; the bracket is one grid step wide and every
verdict also holds at its conservative end. P2c compares the block route and the group route, which share the letters and
`letter_map` of the moment-levels producer; the fixed-space record ties both to `cd_core` matrices.

## Changes after the first output

The first output (commit 05711ec07, sha256 392736ff27618d710b3029534332dfb7aeab18799ae95710197106fc1eee2972) read the top Ritz
vector as an arbitrary vector of a degenerate top pair, and P1b failed there (57 supports below 5e-7, two near and one above).
A reader traced the failure to that choice, which moved the residual by three to four orders of magnitude across BLAS kernels;
the solver now takes the least-residual combination inside the top cluster (34f488f92), and P1b holds for the revised solver
on the same 60 supports. Every other field of the record is unchanged between the two outputs; the predictions file is
unchanged.

## Statements

1. **Second solver at n = 16 to 20 (P1a to P1c hold).** A Lanczos iteration written apart from ARPACK (120 steps, full
   reorthogonalization, start vector cos(0.618 u + 0.3)) puts theta inside the recorded bracket
   [rayleigh_floor, lanczos_ceiling] / 1024 on all 60 supports, at least 20 milli-grid steps from either end (P1a), so the two
   solvers agree within one grid step at every support. Every eigenvalue of A has multiplicity divisible by 4, so after the
   first copy of the top eigenvalue converges, roundoff seeds a second copy and the top Ritz pair turns degenerate; the
   solver takes the combination with the smallest last component inside that cluster, whose true residual
   |A v - theta v| / |v| is below 5e-7 on all 60 supports (P1b). An arbitrary vector of the pair, the first version of this
   producer, gave residuals from 1e-10 to 2e-6 that moved with the BLAS kernel. The verdict reads the class "below 5e-7",
   narrower than the predicted 1e-6, with the band from 5e-7 to 2e-6 recorded as "near" so that a residual close to the
   threshold reads as undecided; the band edges carry no rounding guard, and the stability of the class rests on the two
   byte reproductions under different BLAS core types. The level means of theta / m (5.237, 5.217, 5.636, 5.638 and 5.784 at n = 16 to 20) lie above the
   saturating fit 6.005 - 18.905 / n of the levels record at all five levels (P1c).
2. **Exact second moment of the path sampler at n = 5 to 7 (P2a to P2d hold).** On twelve ANU supports (two each of size 2n
   and 4n per level) and k = 112, 224 and 896, E[X^2] / (mu N_J^2 4^(-n)) is at least 1 in every cell, at most 1.0605 at
   k = 112, at most 1.0036 at k = 224 and 1 + 1e-9 at k = 896. The fixed dimension mu is 2 on every support by the block route
   and by the group route of the fixed-space record. ln N_J / x lies between 2.40 and 3.79 at m = 2n and between 3.92 and 5.28 at m = 4n, x = k lambda / m^2, so with the
   n = 8 cells of the levels record the rate is measured on four levels. The sample count for additive error 1/100 is
   S = E[X^2] / 10^-4; its base-2 logarithm lies between 155 and 1986 on these cells (for example 245.5 at n = 7, m = 14,
   k = 112). Since log2 S = log2(ratio mu) + 2 ln N_J / ln 2 - 2n + 2 log2 100 and the ratio stays near 1 on the measured cells,
   S grows there like exp(2 c x - 2 n ln 2) with c the measured rate. Every measured cell has x above n, the frontier the
   moment-levels record names; below it the identity-reducing words can lift the ratio far above 1, which no cell here
   measures, so x*(n) below follows from the floor term alone: the floor contribution mu N_J^2 4^(-n) / eps^2 stays bounded for x
   below x*(n) = n ln 2 / c and bounded by a polynomial in n for x below x*(n) + O(ln n) / c, while the full sample count
   there also carries the unmeasured ratio, so no bound on S below the frontier follows. Since c rises with m, x*(n) shrinks as the support grows; at the
   measured c it lies between 0.13 n and 0.29 n. Every measured cell has x of at least 10.38, more than five times x*(n) at n = 5
   to 7, and log2 S of at least 155, so the estimator needs more than 2^155 samples on every measured cell; the O(ln n)
   slack of the polynomial window carries no stated constant, so this bounds the measured cells and not the window. **Evidence class:** the cells are exact; the regime is inference, and the rate
   below x = 10 is unmeasured.
3. **Truncation law on new families (P3a to P3c hold).** On the coefficient laws A ({1, 2}), B ({1, ..., 4}) and C
   ({-3, ..., 3} without 0) at n = 7 and 8, J M^2 / (k lambda) at k = 3584 lies between 2.411 and 2.579, below e and 0.0015 to
   0.0045 below rho*(s0) / s0, with s0 = lambda / M^2 between 0.20 and 0.32: the constant of the drawn unit supports holds there
   with M = sum |c_p| in place of m. The four greedy supports reach s0 between 0.62 and 0.999998 (lambda = M^2 to within the
   bracket on one support at n = 8), where rho*(s0) has no root, and J = k at every degree from 112 to 3584, so J M^2 / (k lambda)
   equals 1 / s0 there (1.00 to 1.61): the drawn-support constant fails on greedy supports, and the truncation saves nothing.

The cursor read 317 values of the draw (one byte per index), skipped 53 repeated indices and one coefficient byte of law C,
and dropped no byte.

## Consequence

The second solver gives the control the levels record lacked at n = 16 to 20: two numerical solvers give the same bracket on
every support, and on every support the residual certifies an eigenvalue within 5e-7 of the second solver's value; neither
solver certifies that no larger eigenvalue exists. The path sampler's cost on
the drawn supports grows like exp(2 c (x - x*(n))), with x*(n) = n ln 2 / c and c rising with the support size, and the
truncation shortcut fails exactly where lambda approaches M^2. **Evidence class:** inference from statements 1 to 3.

## What the record does not decide

- The sampler rate below x = 10 and at levels above 8, and any lower bound on a classical algorithm; [the sampler-frontier
  record](../cd-gram-sampler-frontier/README.md) measures the sampler below x = n.
- The truncation law above n = 8 and for coefficient laws outside A, B and C.

## Reproduce

```sh
"$PYTHON" -B -W error scripts/cd_gram_moment_scaling.py --check docs/evidence/cd-gram-moment-scaling/result.json
"$PYTHON" -B -W error scripts/cd_gram_moment_scaling.py --self-test
```

`--out` and then `--check` under OPENBLAS_CORETYPE=Haswell and under OPENBLAS_CORETYPE=SandyBridge ran on the compute
workstation with six workers and one BLAS thread per worker, inside a 12 GB memory cap; both checks reproduced the bytes.
