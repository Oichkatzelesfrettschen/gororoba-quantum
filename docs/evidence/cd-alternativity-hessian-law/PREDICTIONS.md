# Predictions: the tangent Hessian law of the alternativity maximizers at d = 128 and 256

Written 2026-12-11T02:01:39Z, before the first run of `scripts/cd_alternativity_hessian_law.py`. The same prediction was recorded in
scratch at 2026-12-11T00:51:28Z (unretained floating-point runs with seeds of their own); this record retains it with
the seed of [cd-alternativity-moment-max](../cd-alternativity-moment-max/README.md). Notation follows that record: A_n
has dimension d = 2^n under `cd_core.cd_sign`, R(a) = tr M_a^2 / |a|^4 and the zero-divisor value is
R = 8 + (4^(n-1) - 16)/3, so 1368 at d = 128 and 5464 at d = 256.

## Observation behind the law

The retained record shows the lowest tangent Hessian eigenvalue at the best point equal to -4 (R - 8) at d = 16, 32 and
64: -64, -320 and -1344. Three points fix no law.

## Predictions

- **H1 (reach).** Every L-BFGS start from a Gaussian direction ends at R = bound within 1e-6 at d = 128 (64 starts) and
  d = 256 (16 starts), and none exceeds the bound by more than 1e-9. A start below the bound leaves the law untested at
  that start and counts against H1 only.
- **H2 (law).** At every start that reaches the bound, the lowest tangent Hessian eigenvalue is -5440 at d = 128 and
  -21824 at d = 256, within 1e-6 relative. Refutation: a deviation above that at one reaching start.
- **H3 (nullity).** At every reaching start, the tangent Hessian has 11 eigenvalues within 1e-6 times the bound of
  zero, the dimension of the Stiefel family V_2(R^7) of the lower levels. Refutation: another count.
- **H4 (second order).** The top tangent eigenvalue is at most 1e-6 times the bound.
- **Control.** The same functions at d = 16, 32 and 64 return -64, -320 and -1344 with nullity 11 (the self-test).

## Exploratory, no prediction

The doubling lead is untested as a claim. The record keeps, for three maximizers at each of d = 16, 32 and 64:

- the lift ((a, 0) + e_d (a, 0)) / sqrt 2, whose scratch measurement gave R(q) = 2 R(a) at a near-critical point;
- the lift (a, e_1 a) / sqrt 2, whose scratch measurement gave tangent gradient norms of 30 to 610, so non-critical
  points.

Neither run tested a lift of a saddle below the bound, so neither tests the lead as the pool row states it.

## Reading of outcomes

H1 to H4 hold: the law -4 (R - 8) holds on the starts taken at five levels. H2 fails: the law ends at d = 64 or the
maximizer differs from the zero-divisor lifts; the deviation goes to the README. A control fails: no claim is read.
Floating-point L-BFGS maximizers support the law on those starts and prove nothing beyond them.
