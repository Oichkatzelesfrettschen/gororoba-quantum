# Predictions: the maximum of the quartic alternativity moment

Committed before the first run of `scripts/cd_alternativity_moment_max.py`. Notation follows
[cd-left-gram-spectrum](../cd-left-gram-spectrum/PREDICTIONS.md): A_n is the Cayley-Dickson algebra of dimension
d = 2^n under `cd_core.cd_sign`, L_a is left multiplication by a and M_a = L_a^T L_a. The quartic form under test is
R(a) = tr M_a^2 / |a|^4, homogeneous of degree zero, so its maximum over a != 0 is its maximum on the unit sphere. The
alternativity moment of [cd-random-defect-spectral](../cd-random-defect-spectral/README.md) is R(a)/d - 1.

## Hypothesis

A top-dimensional zero divisor of A_n has M_a spectrum {0^(d/2), 1^8, (2^k)^4 for 1 <= k <= n - 3} (BCDI, arXiv
0905.2987, Theorem 8.2), so R = 8 + (4^(n-1) - 16)/3: 24 at d = 16, 88 at d = 32, 344 at d = 64. At d = 16 the value 24
is the maximum by hand (BCDI Corollary 7.3 and Proposition 3.10 give R/16 - 1 = tr(G)^2 - tr(G^2) <= 1/2 for the Gram
matrix G of the imaginary octonion halves). The hypothesis states that the top-dimensional zero divisors maximize R at
every d >= 16. A local search can refute it and cannot prove it.

## Method

Each start runs L-BFGS on -R with the analytic gradient (grad R = 4 L_a^T-contraction of L_a M_a, minus the radial
part). Starts at each d: Gaussian directions; equal-weight sign vectors on random supports of 2, 4, ..., d basis
units ("maximally mixed" starts); and two-blades (e_i +- e_j)/sqrt 2 for 0 < i < j, perturbed by 1e-3, all of them
through d = 32 and a seeded sample at d = 64. The seed is index 27 of the ANU draw of 2026-11-30.

## Predictions

- **C1 (control, Hurwitz).** At d = 4 and 8 every start returns R = d within 1e-9, since M_a = |a|^2 I.
- **C2 (control, proved maximum).** At d = 16 the largest value found is 24 within 1e-7, and no start exceeds
  24 + 1e-9.
- **P1 (the test).** At d = 32 no start exceeds 88 + 1e-9. Refutation: a start above that bound, confirmed by an exact
  rational point a with R(a) > 88 computed in integers.
- **P2 (search power).** At d = 32 at least one start reaches 88 within 1e-6, and its M_a spectrum is
  {0^16, 1^8, 2^4, 4^4} within 1e-6. A maximum found below 88 - 1e-6 leaves the hypothesis untested at d = 32, not
  confirmed.
- **P3 (next level).** At d = 64 no start exceeds 344 + 1e-9, and at least one reaches 344 within 1e-6 with spectrum
  {0^32, 1^8, 2^4, 4^4, 8^4}. Lower confidence on the second clause: 64 directions and fewer starts.
- **P4 (second order).** At the best point at d = 16, 32 and 64, the Riemannian Hessian of R on the tangent space of
  the sphere has no eigenvalue above 1e-6 times R, so the point is a numerical local maximum.

## Reading of outcomes

- P1 holds and P2 holds: the hypothesis survives a search that finds its candidate; the record supports it at d = 32
  and proves nothing beyond the starts taken.
- P1 fails with an exact certificate: the hypothesis is refuted at d = 32; the certificate point and its spectrum go to
  MATH-347's successor.
- A control fails: the search or the multiplication table is wrong, and no claim is read from the run.

## Erratum (2026-12-10, before any result was read)

The zero multiplicity reads d/2 in the hypothesis and 32 in P3. BCDI Theorem 8.2 gives the nonzero eigenvalues 1 (eight
times) and 2^k (four times each, 1 <= k <= n - 3), so the zero multiplicity is d - 8 - 4(n - 3): 4 at d = 16, 16 at
d = 32 and 44 at d = 64. P2 is unchanged; P3's spectrum reads {0^44, 1^8, 2^4, 4^4, 8^4}. The first run stopped at the
script's own consistency check on this count, before it wrote a record.

## Method note (2026-12-10, after the first record)

The first record (commit 5de090424) started the equal-weight sign vectors unperturbed and ran a seeded 256 of the 930
two-blades at d = 32. Review found that its replay failed on a second platform, and that 256 fell short of "all of
them through d = 32" above. The present record perturbs the sign vectors by the same seeded 1e-3 as the two-blades and
runs all 930. No prediction, threshold or falsifier changed.
